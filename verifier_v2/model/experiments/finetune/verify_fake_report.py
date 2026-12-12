"""CPU-verification helper: fabricate SYNTHETIC baseline/fine-tune outputs (label + noise) for every plan row so `ft.py report`
can be exercised end to end. Writes ONLY under verify/. The numbers mean nothing."""
import json
import sys
from pathlib import Path

import numpy as np

import ftlib as F

root = Path(sys.argv[1])
assert "verify" in str(root)
pm, sub = F.load_plan()
rng = np.random.default_rng(0)
for k in range(F.N_FOLDS):
    te = sub[sub.fold == k]
    rows = te.row.to_numpy()
    y = te.label.to_numpy() * 2.0 - 1.0
    d = root / "baseline" / f"fold{k}"; d.mkdir(parents=True, exist_ok=True)
    np.save(d / "test_rows.npy", rows)
    np.save(d / "b1_logits.npy", y * 0.5 + rng.normal(0, 1.5, len(y)))
    np.save(d / "b2_logits.npy", y * 0.6 + rng.normal(0, 1.5, len(y)))
    (d / "DONE.json").write_text("{}")
    for cid, sig in (("last4_lr1e-5", 0.7), ("last4_lr3e-5", 0.9)):
        d = root / "runs_main" / cid / f"fold{k}"; d.mkdir(parents=True, exist_ok=True)
        np.save(d / "test_rows.npy", rows)
        for ep in range(F.EPOCHS + 1):
            np.save(d / f"logits_ep{ep}.npy", y * (0.5 if ep == 0 else sig * ep / 3) + rng.normal(0, 1.5, len(y)))
        (d / "DONE.json").write_text("{}")
print("fake outputs under", root)
