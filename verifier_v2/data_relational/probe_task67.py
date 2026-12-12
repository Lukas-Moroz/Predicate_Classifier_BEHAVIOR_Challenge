"""Task 67 CPU feasibility probe. Run from predicate_classifier with the behavior container."""
import hashlib
import json
import tempfile
from contextlib import contextmanager
from pathlib import Path
import sys

import h5py
import numpy as np
import pandas as pd
from cryptography.fernet import Fernet
from scipy.spatial import ConvexHull, Delaunay
from scipy.spatial.transform import Rotation

sys.path.insert(0, "/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/"
                   "omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311")
from pxr import Usd, UsdGeom, UsdPhysics  # noqa: E402

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data" / "raw"
KEY = Path("/mnt/lustre/koa/scratch/lmoroz/og/data/omnigibson.key")
ASSETS = [
    HERE / "feasibility_assets/behavior-1k-assets-3.7.2rc1__mkstwr.encrypted.usd",
    DATA / "asset_versions/behavior-1k-assets-3.7.2rc1__dszchb.encrypted.usd",
]
INSTANCES = ("tupperware.n.01_1", "electric_refrigerator.n.01_1")
CAMERA_KEY = "videos/observation.rgb.zed_link_camera_0"
OFFSET = -2


@contextmanager
def open_asset(path):
    encrypted = path.read_bytes()
    with tempfile.TemporaryDirectory() as directory:
        usd = Path(directory) / "asset.usd"
        usd.write_bytes(Fernet(KEY.read_bytes()).decrypt(encrypted))
        yield Usd.Stage.Open(str(usd)), hashlib.md5(encrypted).hexdigest()


def mesh_geometry(stage):
    root = stage.GetDefaultPrim()
    base = root.GetChild("base_link")
    xforms = UsdGeom.XformCache()
    world_to_base = np.asarray(xforms.GetLocalToWorldTransform(base).GetInverse())

    def relative_to_base(prim):
        return np.asarray(xforms.GetLocalToWorldTransform(prim)) @ world_to_base

    collision = []
    for prim in Usd.PrimRange(root):
        if not prim.HasAPI(UsdPhysics.CollisionAPI):
            continue
        path = prim.GetPath()
        if not path.HasPrefix(base.GetPath()):
            # The task's fridge door is the only moving collision link. Its
            # geometry can only expand the prefilter beyond the base AABB.
            assert root.GetName() == "dszchb" and path.HasPrefix(root.GetChild("link_0").GetPath()), path
            continue
        points = np.asarray(UsdGeom.Mesh(prim).GetPointsAttr().Get(), dtype=np.float64)
        matrix = relative_to_base(prim)
        collision.append(points @ matrix[:3, :3] + matrix[3, :3])
    collision = np.concatenate(collision)
    collision = collision[ConvexHull(collision).vertices]
    cavities = []
    for link in root.GetChildren():
        if link.GetAttribute("ig:metaLinkType").Get() not in ("fillable", "openfillable"):
            continue
        if root.GetName() == "dszchb":
            joint = UsdPhysics.FixedJoint(base.GetChild("meta__base_link_fillable_0_0_joint"))
            assert joint.GetBody0Rel().GetTargets() == [base.GetPath()]
            assert joint.GetBody1Rel().GetTargets() == [link.GetPath()]
            np.testing.assert_allclose(relative_to_base(link), np.eye(4))
            for index in (0, 1):
                np.testing.assert_allclose(np.array(joint.GetPrim().GetAttribute(f"physics:localPos{index}").Get()), 0)
                q = joint.GetPrim().GetAttribute(f"physics:localRot{index}").Get()
                np.testing.assert_allclose([q.GetReal(), *q.GetImaginary()], [1, 0, 0, 0])
        for prim in Usd.PrimRange(link):
            if prim.GetTypeName() == "Mesh" and not prim.HasAPI(UsdPhysics.CollisionAPI):
                points = np.asarray(UsdGeom.Mesh(prim).GetPointsAttr().Get(), dtype=np.float32)
                cavities.append((Delaunay(points), relative_to_base(prim), points))
    return collision, cavities


def object_uuid(name):
    return np.float32(int(hashlib.md5(name.encode()).hexdigest(), 16) % 10**8)


def extract_poses(group, names, registry, robot="robot"):
    ids = [object_uuid(name) for name in names]
    assert len(set(map(object_uuid, registry))) == len(registry)
    order = {name: index for index, name in enumerate(registry)}
    assert all(order[name] < order[robot] for name in names), (names, list(registry)[-5:])
    robot_uid = object_uuid(robot)
    latest = {}
    state, sizes = group["state"], group["state_size"][:]
    poses = np.empty((len(state), len(names), 7))
    counts = dict.fromkeys(names, 0)
    rejected = dict.fromkeys(names, 0)
    for start in range(0, len(state), 256):
        for t, row in enumerate(state[start:start + 256], start):
            row = row[:sizes[t]]
            robot_hits = np.flatnonzero(row == robot_uid)
            assert len(robot_hits) == 1, (t, robot_hits)
            robot_index = robot_hits[0]
            for j, (name, uid) in enumerate(zip(names, ids)):
                candidates = np.flatnonzero(row == uid)
                hits = [i for i in candidates if i + 15 <= robot_index and row[i + 1] in (0, 1)
                        and np.isfinite(row[i + 2:i + 9]).all()
                        and abs(np.linalg.norm(row[i + 5:i + 9]) - 1) < 1e-3]
                rejected[name] += len(candidates) - len(hits)
                if len(hits):
                    assert len(hits) == 1, (t, name, hits)
                    i = hits[0]
                    pose = row[i + 2:i + 9]
                    assert row[i + 1] in (0, 1) and np.isfinite(pose).all()
                    assert abs(np.linalg.norm(pose[3:]) - 1) < 1e-3
                    latest[name] = pose.copy()
                    counts[name] += 1
                assert name in latest, (t, name)
                poses[t, j] = latest[name]
    return poses, counts, rejected


def bounds(points, pos, rot):
    world = points @ rot.transpose(0, 2, 1) + pos[:, None, :]
    return world.min(axis=1), world.max(axis=1)


def evaluate(poses, scales, inner_points, base_points, cavities):
    pos_a, pos_b = poses[:, 0, :3], poses[:, 1, :3]
    rot_a, rot_b = [Rotation.from_quat(q).as_matrix() for q in poses[:, :, 3:].transpose(1, 0, 2)]
    lo, hi = bounds(inner_points * scales[0], pos_a, rot_a)
    center = (lo + hi) / 2
    base_lo, base_hi = bounds(base_points * scales[1], pos_b, rot_b)
    aabb_margin = np.minimum(center - base_lo, base_hi - center).min(axis=1)

    local = np.einsum("ni,nij->nj", center - pos_b, rot_b) / scales[1]
    in_volume = np.zeros(len(center), dtype=bool)
    margins = []
    for delaunay, matrix, points in cavities:
        mesh_local = (local - matrix[3, :3]) @ np.linalg.inv(matrix[:3, :3])
        in_volume |= delaunay.find_simplex(mesh_local.astype(np.float32)) >= 0
        points_scaled = (points @ matrix[:3, :3] + matrix[3, :3]) * scales[1]
        planes = ConvexHull(points_scaled).equations
        margins.append(-((local * scales[1]) @ planes[:, :3].T + planes[:, 3]).max(axis=1))
    margin = np.max(margins, axis=0)
    # A cavity hit outside the base AABB needs the articulated door AABB.
    labels = np.where(in_volume, np.where(aabb_margin >= 0, 1, -1), 0)
    return labels, margin, aabb_margin


def main():
    with open_asset(ASSETS[0]) as (inner, hash_a), open_asset(ASSETS[1]) as (outer, hash_b):
        inner_pts, _ = mesh_geometry(inner)
        base_pts, cavities = mesh_geometry(outer)
    print(json.dumps(dict(asset_md5=[hash_a, hash_b], inner_hull_vertices=len(inner_pts),
                          fridge_base_hull_vertices=len(base_pts), cavity_meshes=len(cavities))))
    episodes = pd.read_parquet(DATA / "demos/meta/episodes/chunk-067/file-000.parquet").set_index("raw_episode_id")
    for raw in sorted((DATA / "rawdata/task-0067").glob("episode_*.hdf5")):
        eid = int(raw.stem.split("_")[-1])
        published = episodes.loc[eid]
        annotation = json.loads((DATA / "demos" / published.annotation_path).read_text())
        skills = annotation["skill_annotation"]
        placements = [s["frame_duration"] for s in skills if s["skill_description"] == ["place in"]
                      and ["tupperware", "fridge"] in s["object_id"]]
        assert len(placements) == 1, (eid, placements)
        start, end = placements[0]
        with h5py.File(raw) as recording:
            data = recording["data"]
            scene = json.loads(data.attrs["scene_file"])
            names = [scene["metadata"]["task"]["inst_to_name"][k] for k in INSTANCES]
            args = [scene["objects_info"]["init_info"][n]["args"] for n in names]
            assert [a["expected_file_hash"] for a in args] == [hash_a, hash_b]
            registry = scene["state"]["registry"]["object_registry"]
            assert not registry[names[0]].get("joint_pos")
            group = max(data, key=lambda k: int(k.split("_")[1]))
            poses, counts, rejected = extract_poses(data[group], names, registry)
            labels, margin, aabb = evaluate(poses, np.array([a["scale"] for a in args]), inner_pts, base_pts, cavities)
            flips = np.flatnonzero(labels[1:] != labels[:-1]) + 1
            last_frame = int(published.length) - 1
            assert 0 <= last_frame + OFFSET < len(labels)
            print(json.dumps(dict(
                raw_episode=eid, published_episode=int(published.episode_index), group=group, names=names,
                versions=scene["versions"], rows=len(labels), published_frames=last_frame + 1,
                video_start=int(round(published[f"{CAMERA_KEY}/from_timestamp"] * 30)),
                place_in=[start, end], pose_updates=counts, rejected_uuid_hits=rejected,
                last_terminated=bool(data[group]["terminated"][-1]),
                counts={v: int(np.count_nonzero(labels == v)) for v in (-1, 0, 1)},
                transitions=[dict(row=int(t), frame_at_offset_minus_2=int(t - OFFSET), label=int(labels[t]))
                             for t in flips],
                first_raw=int(labels[0]), last_raw=int(labels[-1]),
                last_published_at_assumed_offset=int(labels[last_frame + OFFSET]),
                last_cavity_margin_mm=round(float(1000 * margin[-1]), 3),
                min_positive_base_aabb_margin_mm=round(float(1000 * np.min(aabb[labels == 1], initial=np.inf)), 3),
                closest_cavity_boundary_mm=round(float(1000 * np.min(np.abs(margin))), 6),
            )), flush=True)


if __name__ == "__main__":
    main()
