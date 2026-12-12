from pathlib import Path
from textwrap import wrap
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT=Path(__file__).resolve().parent
lines=[
    "01-stage-setting/04_stills_successful-trash-placement.png",
    "01-stage-setting/05_BDDL_microwave-OPEN-labels.png",
    "01-stage-setting/09_architecture_predicate-verifier.png",
    "12-state-recognition/12_PRIMARY_OPEN-v2-headline.png",
    "12-state-recognition/12_BACKUP_OPEN-v2-per-task.png",
    "13-policy-rollouts/13_PRIMARY_can-at-rim-false-positive.png",
    "13-policy-rollouts/13_SUPPORT_same-detector-crop-for-two-cans.png",
    "13-policy-rollouts/13_BACKUP_v3-placement-score-trace-reviewed.png",
    "14-verification-failures/14_PRIMARY_first-stop-outcomes.png",
]
paths=[ROOT/p for p in lines]+sorted((ROOT/"frames").glob("*"))
width,cell_h,columns,top=480,290,4,130
canvas=Image.new("RGB",(width*columns,top+cell_h*((len(paths)+columns-1)//columns)),"#f6f8fc")
draw=ImageDraw.Draw(canvas)
draw.text((27,24),"BEHAVIOR-1K presentation visuals",fill="#18324b",font=ImageFont.load_default(size=52))
draw.text((28,90),"Slide numbers and recommendation labels are included in the filenames.",fill="#445c70",font=ImageFont.load_default(size=24))
font=ImageFont.load_default(size=20)
for i,path in enumerate(paths):
    im=ImageOps.contain(Image.open(path).convert("RGB"),(width-25,217),Image.Resampling.LANCZOS)
    x,y=i%columns*width,i//columns*cell_h+top
    canvas.paste(im,(x+(width-im.width)//2,y+7+(217-im.height)//2))
    draw.multiline_text((x+13,y+228),"\n".join(wrap(path.name,width=42)),font=font,fill="#142c47",spacing=4)
with (ROOT/"CONTACT_SHEET.png").open("xb") as f:
    canvas.save(f,"PNG")
