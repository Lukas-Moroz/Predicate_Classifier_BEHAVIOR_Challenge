"""Read articulated-joint names/types/limits from an encrypted BEHAVIOR asset USD, without launching Isaac Sim.
Decryption mirrors omnigibson.utils.asset_utils.decrypt_file (Fernet + omnigibson.key). The decrypted USD is written
to a temporary directory and deleted before exit; it is never stored in the project."""
import json, os, sys, tempfile
from cryptography.fernet import Fernet

LIBS = "/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311"
sys.path.insert(0, LIBS)
from pxr import Usd, UsdPhysics  # noqa: E402

key_path, enc_path = sys.argv[1], sys.argv[2]
with tempfile.TemporaryDirectory() as td:
    dec = os.path.join(td, "asset.usd")
    with open(key_path, "rb") as f:
        fer = Fernet(f.read())
    with open(enc_path, "rb") as f, open(dec, "wb") as g:
        g.write(fer.decrypt(f.read()))
    stage = Usd.Stage.Open(dec)
    out = []
    for prim in stage.Traverse():
        t = prim.GetTypeName()
        if "Joint" not in t or t == "PhysicsFixedJoint":
            continue
        rec = {"path": str(prim.GetPath()), "name": prim.GetName(), "type": t}
        for a in ("physics:lowerLimit", "physics:upperLimit", "physics:axis"):
            at = prim.GetAttribute(a)
            if at and at.HasAuthoredValue():
                v = at.Get()
                rec[a] = v if isinstance(v, (int, float, str)) else str(v)
        r = UsdPhysics.Joint(prim)
        rec["body0"] = [str(p) for p in r.GetBody0Rel().GetTargets()]
        rec["body1"] = [str(p) for p in r.GetBody1Rel().GetTargets()]
        out.append(rec)
    stage = None
print(json.dumps({"asset": enc_path, "joints": out}, indent=1))
