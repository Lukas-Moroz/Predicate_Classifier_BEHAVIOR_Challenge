"""Thumbnail and decode existing assets. Input paths are read-only."""
from pathlib import Path
import cv2
from PIL import Image, ImageDraw, ImageFont, ImageOps

audit=Path(__file__).resolve().parent
report=audit.parent
v=report.parent
items=["talk_media_dec03/open-v2-headline.png","talk_media_dec03/microwave-open-labels.png",
       "talk_media_dec03/trash-rim-false-positive.png","talk_media_dec03/predicate-verifier.png",
       "talk_media_dec03/trash-placement-6s.mp4","talk_media_dec03/trash-placement-stills.png",
       "figs/a_open_v2_per_task_v2.png","paper_rollout/first-stop-outcomes.png",
       "figs/b_auroc_vs_strict_bacc_v2.png","figs/c_threshold_spread_open.png",
       "figs/d_oracle_vs_detector.png","figs/e_rollout_trace_trash.png",
       "figs/failures/latch_fridge301.jpg","figs/failures/ontop_chicken_plate_tiles.png",
       "../grounding/loto_detector/sheets/open_task8.jpg"]
page=Image.new("RGB",(1548,((len(items)+2)//3)*300),"#f3f6fa")
draw=ImageDraw.Draw(page); font=ImageFont.load_default(size=18)
for i,rel in enumerate(items):
    path=(report/rel).resolve()
    if path.suffix==".mp4":
        video=cv2.VideoCapture(str(path))
        fps=video.get(cv2.CAP_PROP_FPS); n=int(video.get(cv2.CAP_PROP_FRAME_COUNT))
        assert fps==30 and n==180
        video.set(cv2.CAP_PROP_POS_FRAMES,n//2)
        ok, raw=video.read(); assert ok
        image=Image.fromarray(cv2.cvtColor(raw,cv2.COLOR_BGR2RGB))
        print(path,"video",n,"frames",fps,"fps",image.size)
    else:
        image=Image.open(path).convert("RGB")
        print(path,image.size)
    tile=ImageOps.contain(image,(496,257))
    x,y=(i%3)*516,(i//3)*300
    page.paste(tile,(x+(516-tile.width)//2,y+(257-tile.height)//2))
    draw.text((x+12,y+260),path.name,font=font,fill="#142b42")
with (audit/"existing-asset-inspection.jpg").open("xb") as handle:
    page.save(handle,"JPEG",quality=88)
