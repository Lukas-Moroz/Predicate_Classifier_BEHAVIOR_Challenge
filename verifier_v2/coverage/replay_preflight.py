"""CPU preflight for generalized contact replays: for every task in replay_specs.json, read the first raw episode
(raw_scan/) and compare each replayed object's recorded expected_file_hash with the md5 of the INSTALLED KOA asset
(same check as data_relational/replay_relations_task.check_assets). Tasks where all concrete-pair objects match can be
replayed with no archived-asset binds. Output replay_preflight.json."""
import hashlib, json, glob
from pathlib import Path
import h5py
C = Path(__file__).resolve().parent
OBJ = Path("/mnt/lustre/koa/scratch/lmoroz/og/data/behavior-1k-assets/objects")
S = json.load(open(C / "replay_specs.json"))
md5c = {}
out = {}
for t, s in S.items():
    raw = sorted(glob.glob(str(C / f"raw_scan/rawdata/task-{int(t):04d}/*.hdf5")))[0]
    with h5py.File(raw, "r") as f:
        sc = json.loads(f["data"].attrs["scene_file"])
    i2n = sc["metadata"]["task"]["inst_to_name"]; init = sc["objects_info"]["init_info"]
    res = {}
    for inst in sorted({x for p in s["pairs"] for x in p[1:]}):
        n = i2n.get(inst); a = init.get(n, {}).get("args", {})
        cat, model, exp = a.get("category"), a.get("model"), a.get("expected_file_hash")
        p = OBJ / f"{cat}/{model}/usd/{model}.encrypted.usd"
        if not p.exists(): res[inst] = "missing_asset"; continue
        if p not in md5c: md5c[p] = hashlib.md5(p.read_bytes()).hexdigest()
        res[inst] = "match" if md5c[p] == exp else ("no_expected_hash" if exp is None else "mismatch")
    ok = bool(res) and all(v == "match" for v in res.values())
    out[t] = {"name": s["name"], "og_version": s["og_version"], "n_pairs": len(s["pairs"]), "n_wildcard_pairs": len(s["wildcard_pairs"]),
              "objects": res, "replayable_without_binds": ok}
json.dump(out, open(C / "replay_preflight.json", "w"), indent=1)
ok = [int(t) for t, v in out.items() if v["replayable_without_binds"]]
print(len(out), "tasks;", len(ok), "replayable without binds:", sorted(ok))
import collections; print(collections.Counter(x for v in out.values() for x in v["objects"].values()))
