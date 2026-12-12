"""Collect presentation copies and static audit views from existing experiment outputs."""
from pathlib import Path
import csv
import json
import shutil

import cv2
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

OUT = Path(__file__).resolve().parent
R = OUT.parent
V = R.parent
E = V/"rollout_eval"
S = "picking_up_trash_sel6"
F = "picking_up_trash_sel1"
EP = "picking_up_trash_309_0"
C = ["crop_x0","crop_y0","crop_x1","crop_y1"]
A = E/"scores/oracle_v3_v3joint_thrv2"
B = E/"scores/detector_v3_v3joint_thrv2"
MAIN = "13-policy-rollouts"
COPIES = {
    "01-stage-setting/04_clip_successful-trash-placement.mp4": "talk_media_dec03/trash-placement-6s.mp4",
    "01-stage-setting/04_stills_successful-trash-placement.png": "talk_media_dec03/trash-placement-stills.png",
    "01-stage-setting/05_BDDL_microwave-OPEN-labels.png": "talk_media_dec03/microwave-open-labels.png",
    "01-stage-setting/09_architecture_predicate-verifier.png": "talk_media_dec03/predicate-verifier.png",
    "12-state-recognition/12_PRIMARY_OPEN-v2-headline.png": "talk_media_dec03/open-v2-headline.png",
    "12-state-recognition/12_BACKUP_OPEN-v2-per-task.png": "figs/a_open_v2_per_task_v2.png",
    "12-state-recognition/12_SUPPLEMENT_OPEN-threshold-spread.png": "figs/c_threshold_spread_open.png",
    "12-state-recognition/12_SUPPLEMENT_AUROC-vs-balanced-accuracy.png": "figs/b_auroc_vs_strict_bacc_v2.png",
    f"{MAIN}/13_PRIMARY_can-at-rim-false-positive.png": "talk_media_dec03/trash-rim-false-positive.png",
    "14-verification-failures/14_PRIMARY_first-stop-outcomes.png": "paper_rollout/first-stop-outcomes.png",
    "14-verification-failures/14_PRIMARY_first-stop-outcomes.pdf": "paper_rollout/first-stop-outcomes.pdf",
}


def save_image(im, location):
    with (OUT/location).open("xb") as handle:
        im.save(handle,"PNG")


def copy(source, relative):
    with source.open("rb") as f, (OUT/relative).open("xb") as out:
        shutil.copyfileobj(f,out)


def video_frame(video, frame):
    v = cv2.VideoCapture(str(video))
    fps = v.get(cv2.CAP_PROP_FPS)
    v.set(cv2.CAP_PROP_POS_FRAMES, frame)
    ok,data = v.read()
    v.release()
    assert ok and fps == 30
    return Image.fromarray(cv2.cvtColor(data,cv2.COLOR_BGR2RGB)), frame/fps


def sim_rows(source, run):
    return pd.read_parquet(source/"per_frame.parquet",
                           filters=[("run","=",run),("episode","=",EP)]).sort_values("step")


def original_jpeg(run, step):
    return V/"rollout/runs"/run/"shadow"/EP/"frames/head"/f"{step:06d}.jpg"


def add_frame(records, name, source, episode, index, time, description, use, jpeg=False):
    dest = f"frames/{name}"
    if jpeg:
        copy(source,dest)
    else:
        im,t = video_frame(source,index)
        assert abs(t-time)<1e-7
        save_image(im,dest)
    records.append([dest,str(source),episode,index,time,description,use])


def draw_text(draw,pos,value,size,color="#19334d"):
    draw.text(pos,value,font=ImageFont.load_default(size=size),fill=color)


def crop_example(source, oracle, detector):
    frame = 3282
    rows_o = oracle[oracle.step.eq(frame)&oracle.visible_scored]
    rows_d = detector[detector.step.eq(frame)&detector.visible_scored]
    paired = rows_o.merge(rows_d,on="sample_id",suffixes=("_sim","_det"),validate="one_to_one")
    true, = paired[paired.args_sim.str.startswith("can_of_soda_113")].itertuples(index=False)
    false = paired[paired.label_sim.eq(0)].iloc[0]
    assert true.label_sim == 1 and true.pred_sim == 1 and false.pred_sim == 0
    assert true.pred_det == false.pred_det == 1
    oracle_boxes = [tuple(int(getattr(row,f"{col}_sim")) for col in C) for row in (true,false)]
    db = tuple(int(getattr(true,f"{c}_det")) for c in C)
    assert db == tuple(int(false[f"{c}_det"]) for c in C)
    assert abs(true.logit_det-false.logit_det)<1e-6 and true.query_text_det == false.query_text_det
    im = Image.open(source).convert("RGB")
    image=Image.new("RGB",(1600,900),"#f6f9fc")
    d=ImageDraw.Draw(image)
    draw_text(d,(57,51),"One detector crop, two different cans",52)
    draw_text(d,(59,115),"Same recorded head frame and same INSIDE classifier · different crop sources",25)
    panels = [
        (im.crop(oracle_boxes[0]),"Simulator crop · target A","Truth inside · prediction inside"),
        (im.crop(oracle_boxes[1]),"Simulator crop · target B","Truth outside · prediction outside"),
        (im.crop(db),"Same detector crop for A and B","Prediction inside for both"),
    ]
    for i,(pic,title,subtitle) in enumerate(panels):
        x=57+503*i
        draw_text(d,(x,201),title,26)
        pic=ImageOps.contain(pic,(478,485),Image.Resampling.LANCZOS)
        d.rectangle((x,252,x+480,738), fill="#e6eef6")
        image.paste(pic,(x+(480-pic.width)//2,252+(486-pic.height)//2))
        draw_text(d,(x,762),subtitle,23,"#a0442c" if i==2 else "#19334d")
    draw_text(d,(60,837),"Trash rollout sel6 / episode 309 / simulator step 3282",23)
    save_image(image,f"{MAIN}/13_SUPPORT_same-detector-crop-for-two-cans.png")
    paired[["sample_id","args_sim","label_sim","pred_sim","pred_det","logit_sim","logit_det",
            *[f"{col}_{side}" for col in C for side in ("sim","det")]]].to_csv(
        OUT/f"{MAIN}/13_SUPPORT_same-detector-crop-source-rows.csv",index=False,mode="x")


def trace(oracle, detector):
    item = "can_of_soda_114,trash_can_116"
    o=oracle[oracle.args.eq(item)&oracle.step.between(3160,3700)]
    d=detector[detector.args.eq(item)&detector.step.between(3160,3700)]
    assert o[["label","step","sample_id"]].reset_index(drop=True).equals(
        d[["label","step","sample_id"]].reset_index(drop=True))
    limits=[json.loads((p/"meta.json").read_text())["thresholds_logit"]["inside"] for p in (A,B)]
    assert limits[0]==limits[1]
    assert int(o[o.label.eq(1)].step.min())==3363
    fig, ax=plt.subplots(figsize=(12,5.4),layout="constrained")
    for rows,name,c in ((o,"Simulator crops","#24629e"),(d,"Detector crops","#a34c32")):
        rows=rows[rows.visible_scored]
        ax.scatter(rows.step,rows.logit,s=19,label=name,color=c,alpha=.83)
    ax.axvspan(3363,3700,color="#dcebdc",zorder=0,label="Simulator truth · inside")
    ax.axhline(limits[0],color="#263743",ls="--",lw=1,label="Fixed threshold")
    ax.axvline(3372,color="#697c8e",lw=1.2,ls=":")
    ax.annotate("Selected still · step 3372",(3372,.97),xycoords=("data","axes fraction"),
                xytext=(8,-9),textcoords="offset points",va="top",fontsize=11)
    ax.set(xlim=(3160,3700),xlabel="Simulator step",ylabel="Saved verifier logit",
           title="A correct visual detection and a miss after placement")
    handles, labels=ax.get_legend_handles_labels()
    ax.legend(handles,labels,loc="lower right",ncol=2,frameon=True)
    ax.spines[["top","right"]].set_visible(False)
    fig.suptitle("Trash INSIDE · sel6 / episode 309 / can 114",fontsize=17,fontweight="bold")
    with (OUT/f"{MAIN}/13_BACKUP_v3-placement-score-trace-reviewed.png").open("xb") as handle:
        fig.savefig(handle,format="png",dpi=155)
    plt.close(fig)


def main():
    for dst, source in COPIES.items():
        copy(R/source,dst)
    frames=[]
    success_video=V/"rollout/runs"/S/"videos"/f"{EP}.mp4"
    for no,frame,text,use in (
        (1,2600,"Robot carries the blue can toward the bin.","Opening context"),
        (2,2770,"Gripper brings the can to the rim.","Freeze before release"),
        (3,2785,"Can visible below the rim after release.","Successful placement"),
    ):
        add_frame(frames,f"{no:02d}_sel6-video-{frame}.png",success_video,f"{S}/{EP}",
                  frame,frame/30,text,use)
    for no,run,step,text,use in (
        (4,F,4356,"The gripper holds the blue can above the opening.","True false-positive case"),
        (5,S,3282,"One can is inside while the robot holds another above the bin.","Opposite labels, one detector crop"),
        (6,S,3372,"Orange can is now within the bin.","Simulator crop detects it; detector crop misses it"),
        (7,S,5607,"Near the end of a successful rollout, the model latch fires before the full goal is satisfied.","Premature completion, 395 steps before terminal success"),
        (8,S,6002,"Terminal frame of the successful three-can episode.","Final recognition can agree after a premature stop"),
    ):
        add_frame(frames,f"{no:02d}_{run.rsplit('_',1)[1]}-head-step-{step}.jpg",original_jpeg(run,step),f"{run}/{EP}",
                  step,step/30,text,use,jpeg=True)
    demo=pd.read_parquet(V/"train_sets/open_v2/samples.parquet",
                          filters=[("task_id","=",40),("episode_id","=",8000)])
    demo=demo[(demo.args=="microwave_hjjxmi_0") & demo.frame.isin((974,978))]
    assert len(demo)==2 and demo.sort_values("frame").label.tolist()==[0,1]
    for no,row in enumerate(demo.sort_values("frame").itertuples(),9):
        add_frame(frames,f"{no:02d}_open-v2-microwave-frame-{row.frame}.png",Path(row.video_path),
                  "OPEN v2 task 40 / demo episode 8000",row.frame,row.frame/30,
                  f"Microwave door near the transition. Simulator OPEN label {row.label}.",
                  "Ambiguous OPEN and CLOSED training-frame pair")
    with (OUT/"FRAME_INDEX.csv").open("x",newline="") as handle:
        writer=csv.writer(handle)
        writer.writerow(["labeled_copy","original_path","run_episode","frame_or_step","seconds_from_index_at_30hz","physical_description","presentation_use"])
        writer.writerows(frames)
    o,d = sim_rows(A,S),sim_rows(B,S)
    crop_example(original_jpeg(S,3282),o,d)
    trace(o,d)
    rim,=sim_rows(A,F).query("step == 4356 and args == 'can_of_soda_113,trash_can_116'").itertuples()
    assert rim.label==0 and rim.pred==1 and rim.visible_scored
    save_image(Image.open(original_jpeg(F,4356)).crop(tuple(getattr(rim,c) for c in C)),
               f"{MAIN}/13_SOURCE_exact-rim-classifier-crop.png")
    endpoints=pd.read_csv(R/"paper_rollout/results_v1/oracle_v3_v3joint_thrv2_episode.csv")
    stop,=endpoints[(endpoints.run==S)&(endpoints.episode==EP)].itertuples()
    assert stop.latch_stop==5607 and stop.latch_stop_truth==0 and stop.sim_success==1 and stop.last_step==6002


if __name__=="__main__":
    main()
