"""Fit the v3_joint-selected config under LOTO with detector-crop features. Imports v3_joint/loto_v3.py (not edited).
  python fit_loto.py det            -> oof_det/<cfg>__task<T>.npy  (resumable)
  python fit_loto.py oracle_check T -> refit oracle features on fold T, compare with v3_joint's stored OOF
"""
import json, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
V3 = V2 / "model/experiments/v3_joint"
sys.path.insert(0, str(V3))
import numpy as np, pandas as pd, torch                      # noqa: E402
import loto_v3 as L                                          # noqa: E402

CFG = "A_mlp256_do0.5_wd0.01_ep20"
F = V2 / "model/features"
DET = [f"{F}/40cd097b8b75a743/features.pt::{HERE}/tables/open_hard/samples.parquet",
       f"{F}/32bd5e41ad55a408/features.pt::{HERE}/tables/inside_v2/samples.parquet",
       f"{F}/77044bf2a8e3e061/features.pt::{HERE}/tables/toggled_v1/samples.parquet"]
THREADS = 3


