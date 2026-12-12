"""Contact sheet of OPEN LOTO rows for one task: [full frame: green = oracle crop, red = detector crop,
orange = selected detector box] | oracle crop | detector crop, with label and both OOF predictions.
Usage: crop_sheet.py TASK [N=16] [SEED=0]  -> sheets/open_task<TASK>.jpg (+ .csv of the rows shown)"""
import json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]; V3 = V2 / "model/experiments/v3_joint"
sys.path.insert(0, str(V2 / "model"))
import numpy as np, pandas as pd                     # noqa: E402
from PIL import Image, ImageDraw                     # noqa: E402
import common as mc                                  # noqa: E402

task = int(sys.argv[1]); n = int(sys.argv[2]) if len(sys.argv) > 2 else 16
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 0
CFG = "A_mlp256_do0.5_wd0.01_ep20"
res = json.loads((HERE / "results.json").read_text())["per_predicate"]["open"]
thr_o, thr_d = res["oracle"]["threshold_logit"], res["detector"]["threshold_logit"]
idx = pd.read_parquet(V3 / "pred_index.parquet")
it = idx[idx.task_id == task].copy()
it["s_orc"] = np.load(V3 / "oof_preds" / f"{CFG}__task{task}.npy")
it["s_det"] = np.load(HERE / "oof_det" / f"{CFG}__task{task}.npy")
it = it[(it.predicate == "open") & it.usable]
tab = pd.read_parquet(HERE / "tables/open_hard/samples.parquet")
ex = pd.read_parquet(V2 / "grounding/detector_sets/owlv2_cfd3195b/open_hard/detector_extra.parquet")
d = it.merge(tab[["sample_id", "video_path", "crop_x0", "crop_y0", "crop_x1", "crop_y1", "object_category"]],
             on="sample_id").merge(ex[["sample_id", "oracle_x0", "oracle_y0", "oracle_x1", "oracle_y1",
                                       "obj_x0", "obj_y0", "obj_x1", "obj_y1", "obj_score"]], on="sample_id")
cx, cy = (d.obj_x0 + d.obj_x1) / 2, (d.obj_y0 + d.obj_y1) / 2
d["confused"] = ~((cx >= d.oracle_x0) & (cx <= d.oracle_x1) & (cy >= d.oracle_y0) & (cy <= d.oracle_y1))
d["ok_o"] = (d.s_orc >= thr_o).astype(int) == d.label
d["ok_d"] = (d.s_det >= thr_d).astype(int) == d.label
# stratify: target-open / target-closed / distractor, each split by confused; equal share, seed fixed
d["stratum"] = [("target_" + ("open" if l == 1 else "closed") if r == "target" else "distractor")
                + ("_confused" if c else "_ok") for r, l, c in zip(d.role, d.label, d.confused)]
rng = np.random.default_rng(seed)
strata = sorted(d.stratum.unique()); per = max(1, n // len(strata))
pick = pd.concat([g.iloc[np.sort(rng.choice(len(g), min(per, len(g)), replace=False))] for _, g in d.groupby("stratum")])
counts = d.groupby("stratum").agg(n=("label", "size"), oracle_acc=("ok_o", "mean"), det_acc=("ok_d", "mean"))
print(f"task {task}: {len(d)} usable OPEN rows; thr oracle {thr_o:.2f} detector {thr_d:.2f}\n{counts.round(3)}")
P = 300
tiles = []
for video, g in pick.groupby("video_path"):
    frames = dict(mc.decode_frames(video, sorted(set(g.frame))))
    for r in g.itertuples(index=False):
        im = Image.fromarray(frames[r.frame]).convert("RGB")
        o = im.crop((r.oracle_x0, r.oracle_y0, r.oracle_x1, r.oracle_y1)).resize((P, P))
        c = im.crop((r.crop_x0, r.crop_y0, r.crop_x1, r.crop_y1)).resize((P, P))
        dr = ImageDraw.Draw(im)
        dr.rectangle([r.oracle_x0, r.oracle_y0, r.oracle_x1, r.oracle_y1], outline=(0, 255, 0), width=5)
        dr.rectangle([r.crop_x0, r.crop_y0, r.crop_x1, r.crop_y1], outline=(255, 0, 0), width=4)
        dr.rectangle([r.obj_x0, r.obj_y0, r.obj_x1, r.obj_y1], outline=(255, 160, 0), width=3)
        full = im.resize((P, P))
        t = Image.new("RGB", (3 * P + 20, P + 52), (20, 20, 20))
        for k, x in enumerate((full, o, c)):
            t.paste(x, (k * (P + 10), 52))
        td = ImageDraw.Draw(t)
        sym = lambda ok: "right" if ok else "WRONG"   # noqa: E731
        td.text((4, 2), f"{r.args} [{r.role}] truth={'OPEN' if r.label else 'closed'}  ep{r.episode_id} f{r.frame}"
                f"  {'CONFUSED' if r.confused else ''}  det score {r.obj_score:.2f}", fill=(255, 255, 255))
        td.text((4, 18), f"oracle crop: logit {r.s_orc:+.2f} -> {sym(r.ok_o)}    detector crop: logit {r.s_det:+.2f} -> {sym(r.ok_d)}",
                fill=(255, 255, 255))
        td.text((4, 34), "full frame (green oracle, red det. crop, orange det. box) | oracle crop | detector crop",
                fill=(170, 170, 170))
        tiles.append((r.stratum, t))
tiles.sort(key=lambda x: x[0])
cols = 2; W, H = tiles[0][1].size
rows = int(np.ceil(len(tiles) / cols))
sheet = Image.new("RGB", (cols * (W + 16), rows * (H + 16)), (60, 60, 60))
for i, (_, t) in enumerate(tiles):
    sheet.paste(t, ((i % cols) * (W + 16), (i // cols) * (H + 16)))
out = HERE / f"sheets/open_task{task}.jpg"
sheet.save(out, quality=88)
pick.drop(columns=[]).to_csv(out.with_suffix(".csv"), index=False)
counts.to_csv(out.with_name(f"open_task{task}_strata.csv"))
print(out, sheet.size)
