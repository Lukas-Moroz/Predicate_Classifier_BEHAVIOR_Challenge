"""Tests run BEFORE any experiment (PROTOCOL.md): builder invariants re-derived independently from the raw tables,
input equivalence with train.build_inputs, trainer equivalence with loto_v3.fit_predict, no held-out leakage.
Run: bash run.sh test        (writes logs/test_questions.json)"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402

import loto_q as Q  # noqa: E402

res = {}


def check(name, ok, detail=""):
    res[name] = {"ok": bool(ok), "detail": str(detail)}
    print(("PASS " if ok else "FAIL "), name, detail, flush=True)
    assert ok, name


D = Q.load_q()
R, Qr, man = D["R"], D["Qr"], D["manifest"]
V2 = Q.MODEL_DIR.parent

# 1. held-out / test_episode never present
held = sorted({t for s in man["sources"].values() for t in s["heldout_tasks_dropped"]})
check("no held-out task in rows", not set(R.task_id) & set(held), f"held-out tasks {held}")
check("only train/val splits in rows", set(R.split) <= {"train", "val"}, sorted(R.split.unique()))
check("every qrow points at a pool row", Qr.row.between(0, len(R) - 1).all())

# 2. labels re-derived independently from the raw truth tables
def raw(d):
    s = pd.read_parquet(V2 / f"train_sets/{d}/samples.parquet"); x = pd.read_parquet(V2 / f"train_sets/{d}/samples_extra.parquet")
    s = s.merge(x, on="sample_id", suffixes=("", "_x")); s["flags"] = s["flags"].str.replace("|", ",", regex=False)
    return s.set_index("sample_id")


def fl(s, name):
    return s["flags"].str.split(",").map(lambda f: name in f)


Qs = Qr.merge(R[["row", "sample_id"]], on="row")
ro, ri, rt = raw("open_v2_truth"), raw("inside_v2_truth"), raw("toggled_v1")
def lab(q, g):
    return Qs[Qs.group == g].set_index("sample_id").label

o = lab(Qs, "Q1|open"); check("Q1 open = not near_occluder", (o == (~fl(ro, "near_occluder").loc[o.index]).astype(int)).all(), len(o))
o = lab(Qs, "Q3|open"); check("Q3 open = near_occluder", (o == fl(ro, "near_occluder").loc[o.index].astype(int)).all(), len(o))
o = lab(Qs, "Q4|open"); check("Q4 open = not crop_clipped", (o == (~fl(ro, "crop_clipped").loc[o.index]).astype(int)).all(), len(o))
o = lab(Qs, "Q4|toggled_on"); check("Q4 toggled = not crop_clipped", (o == (~fl(rt, "crop_clipped").loc[o.index]).astype(int)).all(), len(o))
for g, th in (("Q2a|open", .25), ("Q2b|open", .5), ("Q2c|open", .75)):
    o = lab(Qs, g); check(f"{g} = open_frac>={th}", (o == (ro.open_frac.loc[o.index] >= th).astype(int)).all(), len(o))
o = lab(Qs, "Q1|inside"); check("Q1 inside = not not_visible", (o == (~fl(ri, "not_visible").loc[o.index]).astype(int)).all(), len(o))
check("Q1v inside = Q1 inside", (lab(Qs, "Q1v|inside") == o).all())
for g, th in (("Q2d|inside", .02), ("Q2e|inside", .05)):
    o = lab(Qs, g); check(f"{g} = cavity_margin>={th}", (o == (ri.cavity_margin_m.loc[o.index] >= th).astype(int)).all(), len(o))
for pred, src in (("open", ro), ("inside", ri), ("toggled_on", rt)):
    q0 = lab(Qs, f"Q0|{pred}"); check(f"Q0 {pred} = truth label", (q0 == src.label.loc[q0.index]).all() and len(q0) == int((R.src == pred).sum()), len(q0))
    for i in range(3):
        p = lab(Qs, f"Q5p{i}|{pred}"); c = lab(Qs, f"Q5c{i}|{pred}")
        check(f"{pred} paraphrase {i} = Q0, complement {i} = 1-Q0", (p == q0.loc[p.index]).all() and (c == 1 - q0.loc[c.index]).all())
check("undefined stays undefined (inside has no Q3/Q4, toggled no Q1/Q3/Q2)",
      not {"Q3|inside", "Q4|inside", "Q1|toggled_on", "Q3|toggled_on", "Q2a|toggled_on"} & set(Qr.group))
check("Q0 train_ok == usable", (Qr[Qr.qtype == "Q0"].train_ok.to_numpy() == R.usable.to_numpy()[Qr[Qr.qtype == "Q0"].row.to_numpy()]).all())
check("Q1/Q3/Q4 rows participate fully", Qr[Qr.qtype.isin(["Q1", "Q1v", "Q3", "Q4"])].train_ok.all())


# 2b. Q6 (Addendum 2): independent re-derivation from the held-state file and the sidecar
held = pd.read_parquet(V2 / "data_relational/held_replay/held_state.parquet").set_index("sample_id")
q6 = lab(Qs, "Q6|inside")
exp = (held.item_held.loc[q6.index] & (ri.cavity_margin_m.loc[q6.index] >= -0.05) & (ri.cavity_margin_m.loc[q6.index] <= 0)
       & (ri.label_geometry.loc[q6.index] == 0)).astype(int)
check("Q6 = item_held & -0.05<=margin<=0 & inside==0", (q6 == exp).all() and len(q6) == int((R.src == "inside").sum()), f"{len(q6)} rows, {int(q6.sum())} pos")
check("Q6 never touches held-out tasks", not set(Qr[Qr.group == "Q6|inside"].task_id) & set(held_tasks := [11, 82, 83, 85, 86, 89]))
check("Q6 train_ok == usable", (Qr[Qr.qtype == "Q6"].train_ok.to_numpy() == R.usable.to_numpy()[Qr[Qr.qtype == "Q6"].row.to_numpy()]).all())
check("Q6 rows appended after existing rows (A0/A1 order unchanged)", Qr.index[Qr.qtype == "Q6"].min() > Qr.index[Qr.qtype != "Q6"].max())
check("A0/A1 masks exclude Q6", not Q.arm_mask(Qr, "A0")[Qr.qtype == "Q6"].any() and not Q.arm_mask(Qr, "A1")[Qr.qtype == "Q6"].any())
check("Q6 text ids valid", Qr.tid.max() < D["X"].txt.shape[0], f"{Qr.tid.max()} < {D['X'].txt.shape[0]}")
sdummy = np.random.default_rng(0).normal(size=len(Qr))
nr = Q.near_rim(Qr, R, sdummy, 0.0)
check("near_rim runs", nr["n_rim"] > 300 and nr["n_rim_held"] + nr["n_rim_not_held"] == nr["n_rim"], {k: nr[k] for k in ("n_rim", "n_rim_held", "n_rim_not_held")})

# 3. model input equals train.build_inputs on toggled rows (text embeddings recomputed: tiny numeric difference allowed)
from train import build_inputs  # noqa: E402

feat = torch.load(man["sources"]["toggled_on"]["features"], map_location="cpu", weights_only=False)
ref = build_inputs(feat)
sel = Qr[(Qr.group == "Q0|toggled_on")].head(800)
fr = R.set_index("row").loc[sel.row, "feat_row"].to_numpy()
mine = D["X"][torch.from_numpy(sel.index.to_numpy())]
d = float((mine - ref[torch.from_numpy(fr)]).abs().max())
check("LazyRows input == train.build_inputs (toggled, 800 rows)", d < 1e-4, f"max abs diff {d:.2e}")

# 4. trainer equals loto_v3.fit_predict with one group and no auxiliary rows (bitwise)
import loto_v3 as L  # noqa: E402

torch.manual_seed(1)
n, dim = 3000, 64
X = torch.randn(n, dim); w = torch.randn(dim); y = ((X @ w + 0.5 * torch.randn(n)) > 0.8).long()
tr = torch.arange(0, 2400); te = torch.arange(2400, n)
cfg = next(c for c in Q.configs() if c["head"] == "mlp64" and c["epochs"] == 5)
torch.set_num_threads(1)
ref_logits, _, _ = L.fit_predict(cfg, X, y, tr, te)
my_logits, _, info = Q.fit_predict_q(cfg, X, y, torch.zeros(n, dtype=torch.long), tr, torch.zeros(0, dtype=torch.long), te, 1)
check("fit_predict_q == loto_v3.fit_predict (1 group, no aux), bitwise", np.array_equal(ref_logits, my_logits),
      f"max abs diff {np.abs(ref_logits - my_logits).max():.2e}")

# 5. aux rows change training (sanity) and do so deterministically
aux = torch.arange(2400, 2400) ; g = torch.zeros(n, dtype=torch.long); g[1200:2400] = 1
a1, _, _ = Q.fit_predict_q(cfg, X, y, g, tr[:1200], tr[1200:], te, 2)
a2, _, _ = Q.fit_predict_q(cfg, X, y, g, tr[:1200], tr[1200:], te, 2)
check("aux training deterministic and differs from no-aux", np.array_equal(a1, a2) and not np.array_equal(a1, my_logits))

# 6. folds
tasks = Q.fold_tasks(Qr)
check("fold list", len(tasks) > 20, f"{len(tasks)} folds: {tasks}")
(HERE / "logs").mkdir(exist_ok=True)
(HERE / "logs" / "test_questions.json").write_text(json.dumps({"time": time.strftime("%FT%T"), "results": res}, indent=1))
print("ALL TESTS PASSED")
