"""Read articulated-joint limits and Open metadata from encrypted BEHAVIOR asset USDs, without launching Isaac Sim.

Generalizes predicate_training_pilot/scripts/{read_joint_limits.py,read_usd_metadata.py} (copied logic, not imported):
decryption mirrors omnigibson.utils.asset_utils.decrypt_file (Fernet + omnigibson.key); the decrypted USD lives only in a
TemporaryDirectory. For each asset we record, in USD traversal order, every non-fixed joint (type, limits, axis, bodies)
and the default prim's customData['metadata'] Open fields (`openable_joint_ids`, `openable_both_sides`), which is what
DatasetObject.metadata returns (objects/dataset_object.py), plus the md5 of the encrypted file (usd_object.check_hash).

Usage (inside the container, LD_LIBRARY_PATH as in run_all.sh):
  read_usd_open_meta.py KEY OUT.json LABEL=ENCRYPTED_USD [LABEL=ENCRYPTED_USD ...]
"""
import hashlib
import json
import os
import sys
import tempfile

from cryptography.fernet import Fernet

LIBS = "/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311"
sys.path.insert(0, LIBS)
from pxr import Usd, UsdPhysics  # noqa: E402


def plain(v):
    if isinstance(v, (str, int, float, bool)) or v is None:
        return v
    try:
        return {str(k): plain(x) for k, x in dict(v).items()}
    except Exception:
        pass
    try:
        return [plain(x) for x in v]
    except Exception:
        return str(v)


def read(key, enc):
    raw = open(enc, "rb").read()
    out = {"asset": enc, "encrypted_md5": hashlib.md5(raw).hexdigest()}
    with tempfile.TemporaryDirectory() as td:
        dec = os.path.join(td, "a.usd")
        open(dec, "wb").write(Fernet(open(key, "rb").read()).decrypt(raw))
        st = Usd.Stage.Open(dec)
        md = dict(st.GetDefaultPrim().GetCustomData().get("metadata", {}))
        out["metadata_keys"] = sorted(md.keys())
        out["openable_joint_ids"] = plain(md.get("openable_joint_ids"))
        out["openable_both_sides"] = plain(md.get("openable_both_sides"))
        joints = []
        for prim in st.Traverse():
            t = prim.GetTypeName()
            if "Joint" not in t or t == "PhysicsFixedJoint":
                continue
            rec = {"path": str(prim.GetPath()), "name": prim.GetName(), "type": t}
            for a in ("physics:lowerLimit", "physics:upperLimit", "physics:axis"):
                at = prim.GetAttribute(a)
                if at and at.HasAuthoredValue():
                    v = at.Get()
                    rec[a] = v if isinstance(v, (int, float, str)) else str(v)
            j = UsdPhysics.Joint(prim)
            for a in ("physics:localRot0", "physics:localRot1"):
                at = prim.GetAttribute(a)
                if at and at.HasAuthoredValue():
                    q = at.Get()  # Gf.Quatf: (w; x,y,z)
                    rec[a] = [float(q.GetReal())] + [float(c) for c in q.GetImaginary()]
            rec["body0"] = [str(p) for p in j.GetBody0Rel().GetTargets()]
            rec["body1"] = [str(p) for p in j.GetBody1Rel().GetTargets()]
            if rec["body0"]:
                bp = st.GetPrimAtPath(rec["body0"][0])
                xf = {}
                for a in bp.GetAttributes():
                    if a.GetName().startswith("xformOp:") and a.HasAuthoredValue():
                        v = a.Get()
                        xf[a.GetName()] = [float(v.GetReal())] + [float(c) for c in v.GetImaginary()] if hasattr(v, "GetReal") else [float(c) for c in v]
                rec["body0_xform"] = xf
                rec["body0_xform_order"] = [str(x) for x in (bp.GetAttribute("xformOpOrder").Get() or [])]
            joints.append(rec)
        out["joints"] = joints
        st = None
    return out


if __name__ == "__main__":
    key, out_path = sys.argv[1], sys.argv[2]
    res = {}
    for spec in sys.argv[3:]:
        label, path = spec.split("=", 1)
        try:
            res[label] = read(key, path)
        except Exception as e:  # record, never guess
            res[label] = {"asset": path, "error": repr(e)}
        print(label, json.dumps({k: res[label].get(k) for k in ("encrypted_md5", "openable_joint_ids", "error")}),
              [(j["name"], j["type"].replace("Physics", ""), j.get("physics:lowerLimit"), j.get("physics:upperLimit"))
               for j in res[label].get("joints", [])], flush=True)
    json.dump(res, open(out_path, "w"), indent=1)
