"""Read revolute-joint frames and link rest transforms from an encrypted BEHAVIOR asset USD (no Isaac Sim launch).
Decrypted copy lives only in a TemporaryDirectory. Output: JSON with, per joint, body0/body1, localPos0/Rot0 (in
body0 frame), localPos1/Rot1 (in body1 frame), axis, limits; and each link's local-to-world rest matrix."""
import json, os, sys, tempfile
from cryptography.fernet import Fernet
LIBS = "/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311"
sys.path.insert(0, LIBS)
from pxr import Usd, UsdGeom, UsdPhysics  # noqa: E402

key_path, enc_path = sys.argv[1], sys.argv[2]
with tempfile.TemporaryDirectory() as td:
    dec = os.path.join(td, "a.usd")
    with open(key_path, "rb") as f:
        fer = Fernet(f.read())
    with open(enc_path, "rb") as f, open(dec, "wb") as g:
        g.write(fer.decrypt(f.read()))
    st = Usd.Stage.Open(dec)
    out = {"joints": [], "links": {}}
    for p in st.Traverse():
        if p.GetTypeName() == "PhysicsRevoluteJoint":
            j = UsdPhysics.RevoluteJoint(p)
            q0, q1 = j.GetLocalRot0Attr().Get(), j.GetLocalRot1Attr().Get()
            out["joints"].append({
                "name": p.GetName(), "body0": str(j.GetBody0Rel().GetTargets()[0]), "body1": str(j.GetBody1Rel().GetTargets()[0]),
                "localPos0": list(j.GetLocalPos0Attr().Get()), "localRot0_wxyz": [q0.GetReal(), *q0.GetImaginary()],
                "localPos1": list(j.GetLocalPos1Attr().Get()), "localRot1_wxyz": [q1.GetReal(), *q1.GetImaginary()],
                "axis": j.GetAxisAttr().Get(), "lower_deg": j.GetLowerLimitAttr().Get(), "upper_deg": j.GetUpperLimitAttr().Get()})
    for name in ("base_link", "leftdoor", "rightdoor"):
        prim = st.GetPrimAtPath(f"/{st.GetDefaultPrim().GetName()}/{name}")
        m = UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default())
        out["links"][name] = [[m[r][c] for c in range(4)] for r in range(4)]  # USD row-vector convention
    out["root"] = st.GetDefaultPrim().GetName()
print(json.dumps(out, indent=1))
