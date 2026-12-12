"""Read-only lookup of candidate rollout images and aligned prediction rows."""
from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

out = Path(__file__).resolve().parent
v = out.parents[1]
e = v / "rollout_eval"
key = ["run", "episode", "step"]
coords = ["crop_x0", "crop_y0", "crop_x1", "crop_y1"]
cols = [*key,"task_id","label","pred","logit","args","sample_id","visible_scored",*coords]
a = pd.read_parquet(e/"scores/oracle_v3_v3joint_thrv2/per_frame.parquet", columns=cols)
b = pd.read_parquet(e/"scores/detector_v3_v3joint_thrv2/per_frame.parquet", columns=cols)
x = pd.read_parquet(e/"tables/oracle_v3/samples_extra.parquet", columns=["sample_id","image_path"])
m = a.merge(b[["sample_id","pred","logit","visible_scored",*coords]], on="sample_id", validate="one_to_one", suffixes=("_sim","_det")).merge(x,on="sample_id",validate="one_to_one")
trash = m[m.task_id.eq(1)]
success = trash[(trash.run=="picking_up_trash_sel6") & (trash.episode=="picking_up_trash_309_0")]
print("SUCCESS TERMINAL", success[success.step.eq(6002)].to_string(index=False))
print("TRANSITION SEL6")
for args,g in success.groupby("args"):
    print(args)
    gg = g[g.label.eq(1) & g.visible_scored_sim].sort_values("step")
    if len(gg): print(gg.iloc[:8][["step","pred_sim","pred_det","logit_sim","logit_det"]].to_string(index=False))
candidates = [
 ("failed-rim", "picking_up_trash_sel1", 4356, "can_of_soda_113,trash_can_116"),
 ("good-terminal", "picking_up_trash_sel6", 6002, "can_of_soda_115,trash_can_116"),
]
wins = success[success.label.eq(1) & success.visible_scored_sim & success.pred_sim.eq(1) & success.pred_det.eq(0)]
for args,g in wins.groupby("args"):
    for r in g.sort_values("step").iloc[[0,len(g)//2]].itertuples():
        candidates.append(("sim-only-detection",r.run,r.step,args))
visible = success[success.visible_scored_sim]
for _, g in visible[visible.step.between(2770,5850)].groupby("step"):
    if len(g) >= 2 and g.label.nunique() == 2 and g.logit_det.nunique() == 1 and g.pred_sim.eq(g.label).all():
        r = g[g.label.eq(1)].iloc[0]
        candidates.append(("same-detector-crop",r.run,int(r.step),r.args))
        if sum(row[0]=="same-detector-crop" for row in candidates)>=5:
            break
page=Image.new("RGB",(1350,((len(candidates)+3)//4)*260),"#eef3f8")
d=ImageDraw.Draw(page)
f=ImageFont.load_default(size=17)
records=[]
for i,(reason,run,step,args) in enumerate(candidates):
    g=trash[(trash.run==run)&trash.episode.eq("picking_up_trash_309_0")&trash.step.eq(step)]
    r,=g[g.args.eq(args)].itertuples(index=False)
    print("CANDIDATE",i,reason,run,step,args,"truth/pred/sim/det",r.label,r.pred_sim,r.logit_sim,r.pred_det,r.logit_det,r.image_path)
    image=Image.open(r.image_path).convert("RGB")
    thumb=ImageOps.contain(image,(320,202))
    x0,y0=i%4*337,i//4*260
    page.paste(thumb,(x0+(337-thumb.width)//2,y0))
    d.text((x0+8,y0+205),f"{i} {reason}",fill="#14283f",font=f)
    d.text((x0+8,y0+227),f"{r.run.rsplit('_',1)[1]} · step {step} · {r.label}/{r.pred_sim}/{r.pred_det}",fill="#14283f",font=f)
    records.append({"candidate":i,"purpose":reason,**r._asdict()})
with (out/"candidate-preview.png").open("xb") as handle:
    page.save(handle,"PNG")
pd.DataFrame(records).to_csv(out/"candidate-rows.csv",index=False,mode="x")
