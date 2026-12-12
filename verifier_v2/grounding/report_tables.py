"""Compact tables from dev_sample/eval (selected config) -> dev_sample/eval/tables.md + stdout."""
import json
import numpy as np
import pandas as pd
import gcommon
E = gcommon.HERE / "dev_sample/eval"
s = json.loads((E / "summary.json").read_text())
lines = [f"selected: {s['selected']}", ""]
for det in ("owlv2", "gdino"):
    p = pd.read_parquet(E / f"per_row_{det}.parquet")
    p["full_frame_iou"] = p.oracle_crop_frac          # IoU(full frame, oracle crop) = oracle crop area fraction
    lines.append(f"## {det} (tau={s['selected']['tau']}, rule={s['selected']['pair_rule']})")
    def tab(g):
        r = {"n": len(g), "frames": g.frame_key.nunique(),
             "rec50": (g.top1_iou >= .5).mean(), "rec30": (g.top1_iou >= .3).mean(), "mIoU": g.top1_iou.mean(),
             "cropIoU": g.crop_iou_oracle.mean(), "fullIoU": g.full_frame_iou.mean(),
             "cov90": (g.crop_cov_ref >= .9).mean()}
        if "any_iou" in g and g.any_iou.notna().any():
            r["any10_50"] = (g.any_iou >= .5).mean()
        if "n_inst" in g and g.n_inst.notna().any():
            m = g[g.n_inst >= 2]
            r["multi_n"] = len(m)
            r["right_inst_multi"] = m.top1_right_instance.astype(bool).mean() if len(m) else np.nan
            r["other_inst_multi"] = m.top1_other_instance.astype(bool).mean() if len(m) else np.nan
        if "item_found" in g and g.item_found.notna().any():
            r["item_ctr_in_ref"] = g.item_center_in_ref.astype(bool).mean()
            r["cont_IoU_ref"] = g.cont_iou_ref.mean()
        return r
    for ds, g in p.groupby("dataset"):
        g = g.dropna(axis=1, how="all")
        rows = {"ALL": tab(g)}
        if ds != "open_hard":
            rows["ALL ref_exact"] = tab(g[g.ref_exact])
        for c, x in g.groupby("category"):
            rows[c] = tab(x)
        for c, x in g.groupby("role"):
            rows["role=" + c] = tab(x)
        t = pd.DataFrame(rows).T
        lines += [f"### {ds}", t.to_string(float_format=lambda v: f"{v:.2f}"), ""]
out = "\n".join(lines)
(E / "tables.md").write_text(out + "\n")
print(out)
