"""Find which scene objects are serialized in each raw state row (UUID scan), read-only."""
import hashlib, json, sys
from collections import Counter
import h5py, numpy as np

def uuid(name):
    return int(np.float32(int(hashlib.md5(name.encode()).hexdigest(), 16) % (10**8)))

path = sys.argv[1]
h = h5py.File(path, "r")
sc = json.loads(h["data"].attrs["scene_file"])
reg = sc["state"]["registry"]["object_registry"]
names = list(reg.keys())
u2n = {}
for n in names:
    u2n.setdefault(uuid(n), []).append(n)
print("uuid collisions:", {k: v for k, v in u2n.items() if len(v) > 1})
S = h["data/demo_0/state"][()]
sizes = h["data/demo_0/state_size"][()]
print("rows", S.shape, "state_size unique", np.unique(sizes)[:10])
# walk row 0 using n_objs then rely on uuid positions
def objs_in_row(r):
    row = S[r, : sizes[r]]
    n = int(row[0])
    found = [(i, u2n[int(v)][0]) for i, v in enumerate(row) if float(v).is_integer() and int(v) in u2n and v > 1000]
    return n, found
for r in [0, 1, len(S) // 2, len(S) - 1]:
    n, f = objs_in_row(r)
    print(r, "n_objs", n, "found", [(i, nm) for i, nm in f])
# which objects appear ever
cnt = Counter()
for r in range(0, len(S), 25):
    _, f = objs_in_row(r)
    cnt.update(set(nm for _, nm in f))
print("appearance count (every 25th row):", dict(cnt))
print("cabinet init joint_pos:", {k: reg[k].get("joint_pos") for k in names if "cabinet" in k})
