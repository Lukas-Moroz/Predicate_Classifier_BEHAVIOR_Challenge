"""Proof (coverage/open_ext): OmniGibson Open rule for washer_ynwamu_0 (task 31, ep 00310010) from raw state.
Open iff joint > lower + 5% of range (lower 0, upper 115 deg = 2.0071 rad from evidence/usd_open_meta_ext_local3.9.0.json)."""
import json, numpy as np
z = np.load("states/00310010.npz", allow_pickle=True)
print(list(z.keys())[:20])
meta = json.loads(str(z["meta"])) if "meta" in z else {}
keys = [k for k in z.keys() if "washer" in k]
print(keys)
for k in keys:
    a = z[k]; print(k, a.shape, a.dtype)
j = z["joint_pos/washer_ynwamu_0"][:, 0]; T = int(z["T"])
lo, hi = 0.0, np.deg2rad(115.00003814697266); thr = lo + 0.05 * (hi - lo)
lab = (j > thr).astype(int)
flips = np.flatnonzero(np.diff(lab)) + 1
out = {"T": T, "threshold_rad": float(thr), "joint_min": float(j.min()), "joint_max": float(j.max()), "rows_open": int(lab.sum()),
       "frac_open": float(lab.mean()), "flip_rows": flips.tolist()[:20], "n_flips": int(len(flips)),
       "near_threshold_rows(+-2.5%)": int((np.abs(j - thr) < 0.025 * (hi - lo)).sum())}
print(json.dumps(out)); json.dump(out, open("evidence/proof_washer_task31_ep00310010.json", "w"), indent=1)
