"""Plumbing assertions on the *_sub40 dirs (NOT results). Run via smoke.sh."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import splib as S  # noqa: E402
from splib import L3, log  # noqa: E402
import numpy as np  # noqa: E402
import torch  # noqa: E402

torch.set_num_threads(2)
from common import set_determinism  # noqa: E402
set_determinism(0, "strict")
tag = sys.argv[1] if len(sys.argv) > 1 else S.TAGS[0]
L = S.load_all(tag, S.FEATURE_ROOT, "_sub40", local="pool")
dl, inp, y = L["dl"], L["inp"], L["y"]
n = len(dl)
log(f"{tag}: local rows {n}, pooled dim {inp.A.shape[1]}, cells {inp.cells['grid2x2'].k}/{inp.cells['grid4x4'].k} x Dv {inp.cells['grid4x4'].dv}")
sel = np.flatnonzero((dl.pool & dl.usable).to_numpy())
tr = torch.from_numpy(sel[: int(len(sel) * 0.7)])
if int(y[tr].sum()) in (0, len(tr)):
    tr = torch.from_numpy(sel)
te = torch.arange(n)
cfgs = {c["id"]: c for c in S.spatial_configs()}
# 1. general fitter == loto_v3.fit_predict for G and GC configs (bitwise)
for cid in ("G_mlp256_do0.5_wd0.01_ep20", "GC_linear_wd0.01_ep20"):
    c = cfgs[cid]
    a, _, _ = S.fit_predict_sp(c, inp, y, tr, te)
    b, _, _ = S.fit_any(c, inp, y, tr, te)
    assert np.array_equal(a, b), cid
    log(f"fit_predict_sp == loto_v3.fit_predict (bitwise) for {cid}")
# 2. cell gather == load_spatial.concat_inputs for S2
from load_spatial import concat_inputs, load_spatial  # noqa: E402
d = S.feature_dirs(tag, S.FEATURE_ROOT, "_sub40")[0][1]
feat = load_spatial(d)
src0 = np.flatnonzero(L["dl"].source.to_numpy() == 0)
rows = L["dl"].index[src0]
pos = (L["local"] - 0)[src0]
x_ref = concat_inputs(feat, pos, grid="grid2x2")
cells = inp.cells["grid2x2"].gather(src0)
x_mine = torch.cat([inp.A[src0][:, : feat["img_emb"].shape[1]], cells.flatten(1)], 1)
assert torch.allclose(x_ref[:, : feat["img_emb"].shape[1]], x_mine[:, : feat["img_emb"].shape[1]], atol=1e-6)
assert torch.allclose(x_ref, x_mine, atol=1e-6), "cell gather/normalisation differs from load_spatial.concat_inputs"
log("Cells.gather == load_spatial.concat_inputs (global part is the first D columns of A; cells identical)")
# 3. every candidate family runs one fit and gives finite logits of the right shape
for fam in S.INPUTS:
    c = next(c for c in cfgs.values() if c["input"] == fam and c["epochs"] == 20 and c["head"] in ("mlp256", "attn"))
    c = {**c, "epochs": 2}
    lg, _, info = S.fit_any(c, inp, y, tr, te)
    assert lg.shape == (n,) and np.isfinite(lg).all(), fam
    log(f"{fam}: {c['id']} (2 epochs) finite logits, train loss {info['epoch_train_loss']}")
# 4. determinism: same fit twice, S4 attn
c = {**cfgs["AT_attn_do0.5_wd0.01_ep20"], "epochs": 2}
l1 = S.fit_any(c, inp, y, tr, te)[0]; l2 = S.fit_any(c, inp, y, tr, te)[0]
assert np.array_equal(l1, l2)
log("AT fit is deterministic (bitwise, same process, 2 threads)")
# 5. config list
ids = [c["id"] for c in S.spatial_configs()]
assert len(ids) == 50 and sum(i.startswith(("G_", "GC_")) for i in ids) == 40
log("SMOKE_TEST_OK (plumbing only)")
