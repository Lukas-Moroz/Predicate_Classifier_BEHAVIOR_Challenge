"""Visibility strata from measured depth (evidence/validation_v2/depth_visibility_per_frame.parquet), cabinet size at
the 128x128 input, and openness margin. Read-only; writes OUT_DIR/visibility_strata.{json,parquet}.
genuinely_visible: projected cabinet covers >= MIN_AREA px at 128x128 AND >= 50% of its predicted pixels are not
occluded by a nearer surface (measured depth). Occlusion here = depth-measured, at 8-px grid resolution."""
import json, sys
import pandas as pd
vis_pq, idx_pq, res_pq, out = sys.argv[1:5]
MIN_AREA = 256  # 16x16 px at 128x128
v = pd.read_parquet(vis_pq)
i = pd.read_parquet(idx_pq)
r = pd.read_parquet(res_pq)[["episode_index", "frame_index", "t_door_edge_disp128_at_threshold_max", "d_center_in_frame"]]
m = v.merge(i[["episode_index", "frame_index", "vis_center_in_image", "open_target", "split", "skill", "flag_any",
               "open_frac_left", "open_frac_right"]], on=["episode_index", "frame_index"]).merge(r, on=["episode_index", "frame_index"])
m["area128"] = m.hit_px / 8100 * 128 * 128
m["unocc_frac"] = (m.hit_px - m.occluded_px) / m.hit_px.clip(lower=1)
m["genuinely_visible"] = (m.area128 >= MIN_AREA) & (m.unocc_frac >= 0.5)
m["margin"] = m[["open_frac_left", "open_frac_right"]].max(1)
m["clear_state"] = (m.margin < 0.01) | (m.margin > 0.15)
gv = m[m.genuinely_visible]
outj = {
    "frames": len(m), "in_frustum_any_px": int((m.hit_px > 0).sum()), "center_in_frame_proxy": int(m.vis_center_in_image.sum()),
    "genuinely_visible": int(len(gv)),
    "in_frustum_but_too_small(<16x16 at 128)": int(((m.hit_px > 0) & (m.area128 < MIN_AREA)).sum()),
    "in_frustum_but_>=50pct_occluded": int(((m.area128 >= MIN_AREA) & (m.unocc_frac < 0.5)).sum()),
    "not_in_frustum": int((m.hit_px == 0).sum()),
    "area128_median_when_visible": round(float(gv.area128.median()), 1),
    "genuinely_visible_open_closed_by_split": {s: [int(g.open_target.sum()), int((~g.open_target).sum())] for s, g in gv.groupby("split")},
    "genuinely_visible_clear_state(margin<0.01 or >0.15)": int(gv.clear_state.sum()),
    "genuinely_visible_ambiguous_band(0.01..0.15)": int((~gv.clear_state).sum()),
    "genuinely_visible_door_skill_open_closed_by_split": {s: [int(g.open_target.sum()), int((~g.open_target).sum())]
        for s, g in gv[gv.skill.str.contains("open door|close door")].groupby("split")},
}
print(json.dumps(outj, indent=1))
json.dump(outj, open(f"{out}/visibility_strata.json", "w"), indent=1)
m[["episode_index", "frame_index", "area128", "unocc_frac", "genuinely_visible", "margin", "clear_state"]].to_parquet(f"{out}/visibility_strata.parquet")
