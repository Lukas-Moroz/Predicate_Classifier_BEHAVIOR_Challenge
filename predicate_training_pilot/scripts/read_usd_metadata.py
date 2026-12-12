"""Print the default prim's customData['metadata'] (what DatasetObject.metadata returns) from an encrypted asset USD,
restricted to Open-related keys. Decrypted copy only in a TemporaryDirectory."""
import json, os, sys, tempfile
from cryptography.fernet import Fernet
sys.path.insert(0, "/opt/conda/envs/behavior/lib/python3.11/site-packages/isaacsim/extscache/omni.usd.libs-1.0.1+69cbf6ad.lx64.r.cp311")
from pxr import Usd  # noqa: E402
key, enc = sys.argv[1], sys.argv[2]
with tempfile.TemporaryDirectory() as td:
    dec = os.path.join(td, "a.usd")
    open(dec, "wb").write(Fernet(open(key, "rb").read()).decrypt(open(enc, "rb").read()))
    st = Usd.Stage.Open(dec)
    md = dict(st.GetDefaultPrim().GetCustomData().get("metadata", {}))
    def plain(v):
        try:
            return {k: plain(x) for k, x in dict(v).items()}
        except Exception:
            try:
                return [plain(x) for x in v] if not isinstance(v, str) else v
            except Exception:
                return str(v)
    print(json.dumps({"asset": os.path.basename(enc), "metadata_keys": sorted(md.keys()),
                      "openable_joint_ids": plain(md.get("openable_joint_ids")),
                      "openable_both_sides": plain(md.get("openable_both_sides"))}, default=str))
