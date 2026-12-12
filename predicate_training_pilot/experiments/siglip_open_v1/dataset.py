"""Build a manifest of native-pixel crop coordinates and RGB projection previews."""
import argparse
import hashlib
import itertools
import json
import sys
from pathlib import Path

import av
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent
PILOT = ROOT.parents[1]
sys.path.insert(0, str(PILOT / "scripts"))
from build_dataset import F_OPEN, K_HEAD, RX_PI, TARGET, W_HEAD, quat2mat, robot_base_poses
from depth_geometry_check import Cabinet, rz

DEMOS = PILOT / "data/demos"
CAMERA = "zed_link_camera_0"
VKEY = f"videos/observation.rgb.{CAMERA}"
VIDEO = DEMOS / VKEY / "chunk-008/file-000.mp4"
SIGNS = np.array(list(itertools.product((-1, 1), repeat=3)))
EDGES = [(i, i ^ bit) for i in range(8) for bit in (1, 2, 4) if i < i ^ bit]


def read(path):
    return json.loads(path.read_text())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def link_boxes(cab, joints):
    yield cab.base_c + SIGNS * cab.base_h
    for (p, r0, r1, c, h), q in zip(cab.doors, joints, strict=True):
        yield p + (c + SIGNS * h) @ (r0 @ rz(q) @ r1.T).T


def project(points, pose, scale, base, extr):
    world = pose[:3] + (points * scale) @ quat2mat(pose[3:]).T
    robot = (world - base[:3]) @ quat2mat(base[3:])
    camera = (robot - extr[:3]) @ (quat2mat(extr[3:]) @ RX_PI)
    return camera


def pixel(points):
    return (points @ K_HEAD.T)[:, :2] / points[:, 2, None]


def crop_box(points):
    near = 0.05
    front = points[:, 2] >= near
    parts = list(points[front])
    for i, j in EDGES:
        if front[i] != front[j]:
            a, b = points[i], points[j]
            parts.append(a + (b - a) * ((near - a[2]) / (b[2] - a[2])))
    if not parts:
        return np.full(4, -1), np.full(4, np.nan)
    uv = pixel(np.array(parts))
    low, high = uv.min(0), uv.max(0)
    raw = np.r_[low, high]
    pad = max(8, 0.25 * float((high - low).max()))
    box = np.clip(np.r_[np.floor(low - pad), np.ceil(high + pad)], 0, W_HEAD).astype(int)
    return box, raw


def decode(selected):
    """Yield keyed RGB crops. Global frame IDs are checked against the source PTS."""
    wanted = {int(row.video_frame): row for row in selected.itertuples()}
    if len(wanted) != len(selected) or not wanted:
        raise ValueError("Missing or duplicate video-frame IDs")
    last = max(wanted)
    with av.open(str(VIDEO)) as container:
        stream = container.streams.video[0]
        assert (stream.width, stream.height) == (W_HEAD, W_HEAD) and stream.average_rate == 30
        stream.thread_type = "AUTO"
        for i, image in enumerate(container.decode(stream)):
            assert image.pts * stream.time_base * 30 == i, (i, image.pts)
            row = wanted.pop(i, None)
            if row is not None:
                rgb = Image.fromarray(image.to_ndarray(format="rgb24"))
                yield row, rgb
            if i == last:
                break
    assert not wanted, sorted(wanted)


def build(meta_path, output):
    output.mkdir()
    ds, evidence = PILOT / "data/dataset", PILOT / "evidence"
    qc = pd.read_parquet(ds / "index_qc.parquet").sort_values(["episode_index", "frame_index"])
    qc = qc.reset_index(drop=True)
    split_file = PILOT / "data/splits.json"
    splits = {s: read(split_file)[s] for s in ("train", "val", "test")}
    episode_split = {ep: s for s, eps in splits.items() for ep in eps}
    assert len(episode_split) == sum(map(len, splits.values())) == 10
    assert qc.split.equals(qc.episode_index.map(episode_split))
    assert np.array_equal(qc.raw_row_visual, np.maximum(qc.frame_index - 2, 0))
    assert qc.flag_any.sum() == 146

    episode_file = DEMOS / "meta/episodes/chunk-008/file-000.parquet"
    frame_file = DEMOS / "data/chunk-008/file-000.parquet"
    col = f"observation.robot2cam_pose.{CAMERA}"
    pose_table = pd.read_parquet(frame_file, columns=["episode_index", "frame_index", col])
    pose_table = pose_table.set_index(["episode_index", "frame_index"])[col]
    episodes = pd.read_parquet(episode_file).set_index("episode_index")
    joint_file = evidence / "validation_v2/usd_joint_frames_tynnnw.json"
    limit_file = evidence / "joint_limits.json"
    limits = read(limit_file)["tynnnw"]["joints"]
    lo = np.array([j["lower_rad"] for j in limits])
    hi = np.array([j["upper_rad"] for j in limits])
    cab = Cabinet(read(meta_path), read(joint_file))
    closed = np.concatenate(list(link_boxes(cab, lo)))
    lower, upper = closed.min(0) - 0.02, closed.max(0) + 0.02
    envelope = (lower + upper) / 2 + SIGNS * (upper - lower) / 2
    records, diagnostics, sample_ids = [], {}, []
    files = [meta_path, episode_file, frame_file, joint_file, limit_file, split_file, VIDEO,
             ds / "index_qc.parquet", ds / "manifest.json", PILOT / "scripts/build_dataset.py",
             PILOT / "scripts/depth_geometry_check.py",
             evidence / "alignment_visual_base.jsonl", evidence / "alignment_visual_cabinet.jsonl"]
    assert episodes.loc[qc.episode_index.unique(), f"{VKEY}/file_index"].eq(0).all()
    for ep, group in qc.groupby("episode_index"):
        rid = int(group.raw_episode_id.iloc[0])
        raw_path = PILOT / f"data/raw/episode_{rid:08d}.hdf5"
        label_path = ds / f"labels_{rid:08d}.npz"
        files.extend((raw_path, label_path, DEMOS / f"annotations/task-0008/episode_{rid:08d}.json"))
        base, scene = robot_base_poses(raw_path)
        scale = np.array(scene["objects_info"]["init_info"][TARGET]["args"]["scale"])
        with np.load(label_path) as labels:
            poses = labels[f"pose/{TARGET}"]
            joints = labels[f"joint_pos/{TARGET}"]
            raw_open = labels[f"open/{TARGET}"]
        fraction = (joints[group.raw_row_visual] - lo) / (hi - lo)
        assert np.array_equal((fraction > F_OPEN).any(1), group.open_target)
        assert np.array_equal(raw_open[group.raw_row_visual], group.open_target)
        assert np.allclose(fraction, group[["open_frac_left", "open_frac_right"]], atol=1e-6)
        start = round(float(episodes.loc[ep, f"{VKEY}/from_timestamp"]) * 30)
        assert np.array_equal(group.frame_index, np.arange(0, episodes.loc[ep, "length"], 3))
        extrinsics = pose_table.loc[list(zip(group.episode_index, group.frame_index))]
        for row, extr in zip(group.itertuples(), extrinsics, strict=True):
            r = row.raw_row_visual
            assert np.isfinite(extr).all() and np.isclose(np.linalg.norm(extr[3:]), 1, atol=1e-3)
            points = project(envelope, poses[r], scale, base[r], extr)
            box, uv = crop_box(points)
            records.append([start + row.frame_index, *box, *uv])
        eligible = group[~group.flag_not_in_view & ~group.flag_any &
                         group.skill.str.contains("open door|close door")]
        for _, subset in eligible.groupby("open_target"):
            if len(subset):
                sample_ids.extend(subset.sample(min(2, len(subset)), random_state=42).index)
        for i in sample_ids[-4:]:
            if i not in group.index:
                continue
            row = group.loc[i]
            r = row.raw_row_visual
            extr = pose_table.loc[(ep, row.frame_index)]
            diagnostics[i] = [project(box, poses[r], scale, base[r], extr) for box in link_boxes(cab, joints[r])]

    cols = ["video_frame", "x0", "y0", "x1", "y1", "project_x0", "project_y0", "project_x1", "project_y1"]
    qc = qc.join(pd.DataFrame(records, columns=cols))
    qc["has_crop"] = (qc.x1 - qc.x0 >= 16) & (qc.y1 - qc.y0 >= 16)
    assert qc.loc[~qc.flag_not_in_view, "has_crop"].all()
    qc.to_parquet(output / "frames.parquet", index=False)
    sheets(qc.loc[sorted(sample_ids)], diagnostics, output)
    counts = {}
    for split, g in qc.groupby("split"):
        visible = g.has_crop & ~g.flag_not_in_view
        clean = visible & ~g.flag_any
        masks = {"all": np.ones(len(g), bool), "visible_clean": clean,
                 "door_skill_clean": clean & g.skill.str.contains("open door|close door")}
        counts[split] = {k: {"open": int(g.loc[m, "open_target"].sum()),
                            "closed": int((~g.loc[m, "open_target"]).sum())} for k, m in masks.items()}
    manifest = {"splits": splits, "counts": counts, "calibration": K_HEAD.tolist(),
                "native_resolution": [W_HEAD, W_HEAD], "rgb_hz": 30, "sample_hz": 10,
                "state_offset": -2, "oracle_crop": "Fixed cabinet body and closed-door envelope, 25% projected padding",
                "frame_table_sha256": sha(output / "frames.parquet"),
                "input_sha256": {str(p.relative_to(PILOT) if p.is_relative_to(PILOT) else p): sha(p) for p in files}}
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(counts, indent=2))


def sheets(selection, diagnostics, output):
    sizes = (285, 175)
    rows = []
    for row, rgb in decode(selection):
        crop = rgb.crop((row.x0, row.y0, row.x1, row.y1))
        draw = ImageDraw.Draw(rgb)
        draw.rectangle((row.x0, row.y0, row.x1 - 1, row.y1 - 1), outline="yellow", width=3)
        for geometry, color in zip(diagnostics[row.Index], ("lime", "cyan", "magenta"), strict=True):
            if (geometry[:, 2] <= 0.05).any():
                continue
            uv = pixel(geometry)
            for i, j in EDGES:
                draw.line((*uv[i], *uv[j]), fill=color, width=3)
        tile = Image.new("RGB", (sum(sizes), sizes[0] + 20))
        tile.paste(rgb.resize((sizes[0], sizes[0])), (0, 20))
        crop.thumbnail((sizes[1], sizes[0]))
        tile.paste(crop, (sizes[0], 20))
        ImageDraw.Draw(tile).text((4, 3), f"{row.split} ep{row.episode_index}:{row.frame_index} "
                                 f"{'OPEN' if row.open_target else 'CLOSED'}", fill="white")
        rows.append(tile)
    for start in range(0, len(rows), 12):
        page = rows[start:start + 12]
        width, height = page[0].size
        sheet = Image.new("RGB", (4 * width, ((len(page) + 3) // 4) * height))
        for i, tile in enumerate(page):
            sheet.paste(tile, (i % 4 * width, i // 4 * height))
        sheet.save(output / f"contact-{start // 12 + 1}.jpg", quality=90)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("asset_metadata", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.asset_metadata, args.output)
