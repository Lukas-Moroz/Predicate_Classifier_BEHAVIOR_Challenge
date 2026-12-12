"""Render slide assets from the recorded OPEN v2 and paired rollout v3 results."""
from pathlib import Path
import json

import cv2
import pandas as pd
from PIL import Image, ImageDraw, ImageFont, ImageOps

OUT = Path(__file__).resolve().parent
V = OUT.parents[1]
INK, BLUE, RED, MUTED, BG = "#142c47", "#255f9b", "#a0442c", "#435c73", "#f7f9fc"


def text(draw, pos, value, size, color=INK):
    draw.text(pos, value, font=ImageFont.load_default(size=size), fill=color)


def slide(title, subtitle):
    image = Image.new("RGB", (1600, 900), BG)
    draw = ImageDraw.Draw(image)
    text(draw, (66, 60), title, 55)
    text(draw, (69, 140), subtitle, 27, MUTED)
    return image, draw


def save(image, name):
    with (OUT / name).open("xb") as out:
        image.save(out, "PNG")


def opening():
    pool = V / "train_sets/open_v2"
    demo = pd.read_parquet(pool / "samples.parquet",
                           filters=[("task_id", "=", 40), ("episode_id", "=", 8000)])
    joint = pd.read_parquet(pool / "samples_extra.parquet", filters=[("raw_episode_id", "=", 400010)])
    specs = [(974, 0), (978, 1), (1260, 1)]
    frames = demo.merge(joint, on="sample_id", validate="one_to_one")
    frames = frames[frames.role.eq("target") & frames.frame_in_episode.isin(f for f, _ in specs)]
    assert frames.video_path.nunique() == 1 and frames.args.nunique() == 1
    assert frames.frame_in_episode.sub(2).eq(frames.raw_row).all() and frames.split.eq("train").all()
    video = cv2.VideoCapture(frames.video_path.iloc[0])
    page, draw = slide("How the simulator labels OPEN", "One microwave, one demonstration, three recorded head-camera frames")
    for i, (frame, label) in enumerate(specs):
        row, = list(frames[frames.frame_in_episode.eq(frame)].itertuples(index=False))
        assert row.label == row.label_raw == label == (row.open_frac > .05)
        assert not row.offset_ambiguous and not row.limit_sensitive
        video.set(cv2.CAP_PROP_POS_FRAMES, int(row.frame))
        ok, frame_bgr = video.read()
        assert ok
        rgb = Image.fromarray(cv2.cvtColor(frame_bgr, cv2.COLOR_BGR2RGB))
        crop = rgb.crop((row.crop_x0, row.crop_y0, row.crop_x1, row.crop_y1))
        thumbnail = ImageOps.contain(crop, (475, 380), Image.Resampling.LANCZOS)
        x = 67 + i * 494
        draw.rounded_rectangle((x, 231, x + 471, 626), radius=10, fill="#e9eff6")
        page.paste(thumbnail, (x + (471-thumbnail.width)//2, 231 + (395-thumbnail.height)//2))
        draw.rounded_rectangle((x, 652, x + 167, 698), radius=10, fill=BLUE if label else "#4b5e71")
        text(draw, (x+14, 660), "OPEN = " + str(label), 27, "#ffffff")
        text(draw, (x, 721), f"{row.open_frac:.1%} of joint travel", 31)
        print(f"OPEN v2 task 40 episode 8000 frame {frame}, video frame {row.frame}, raw row {row.raw_row}, label {label}")
    text(draw, (68, 826), "The simulator marks this door open once its joint travels beyond 5% of its range.", 25, MUTED)
    save(page, "microwave-open-labels.png")


def ground_truth_failure():
    rr = V / "rollout_eval"
    sample = "roll|picking_up_trash_sel1|picking_up_trash_309_0|004356|inside|can_of_soda_113,trash_can_116"
    row, = pd.read_parquet(rr / "scores/oracle_v3_v3joint_thrv2/per_frame.parquet",
                           filters=[("sample_id", "=", sample)]).itertuples(index=False)
    record, = pd.read_parquet(rr / "tables/oracle_v3/samples_extra.parquet",
                              filters=[("sample_id", "=", sample)]).itertuples(index=False)
    assert row.label == 0 and row.pred == 1 and row.visible_scored
    rgb = Image.open(record.image_path).convert("RGB")
    bounds = (row.crop_x0, row.crop_y0, row.crop_x1, row.crop_y1)
    crop = rgb.crop(bounds)
    ImageDraw.Draw(rgb).rectangle(bounds, outline="#f7cf50", width=7)
    page, draw = slide("False positive at the bin rim", "The gripper holds the blue can above the bin opening.")
    page.paste(rgb.resize((565, 565), Image.Resampling.LANCZOS), (67, 211))
    zoom = ImageOps.contain(crop, (630, 434), Image.Resampling.LANCZOS)
    page.paste(zoom, (734, 211))
    text(draw, (67, 792), "Head camera · yellow box is the classifier crop", 24, MUTED)
    text(draw, (734, 665), "Simulator label  ·  INSIDE = false", 34)
    text(draw, (734, 723), "Classifier prediction  ·  INSIDE = true", 34, RED)
    text(draw, (734, 802), "Shadow rollout · trash, episode 309, step 4356", 23, MUTED)
    print(f"False positive {sample}, logit {row.logit:.6f}, label {row.label}")
    save(page, "trash-rim-false-positive.png")


def main_result():
    source = V / "model/experiments/strict_threshold/open_v2/results_open_v2.json"
    record = json.loads(source.read_text())["open_v2_selected"]["predicates"]["open"]
    metrics = record["strict"]
    assert metrics["folds"] == 24 and metrics["ahead"] == 23
    page, draw = slide("The camera beats elapsed time on OPEN", "Mean balanced accuracy across 24 left-out development tasks")
    left, top, width = 68, 263, 836
    for y, description, key, color in ((top, "Frozen SigLIP verifier", "model", BLUE),
                                        (top + 222, "Elapsed-time baseline", "elapsed", "#67788b")):
        text(draw, (left, y), description, 32)
        draw.rounded_rectangle((left, y+62, left+width, y+127), radius=12, fill="#e6ecf3")
        draw.rounded_rectangle((left, y+62, left+metrics[key]*width, y+127), radius=12, fill=color)
        text(draw, (left+metrics[key]*width-103, y+71), f"{metrics[key]:.3f}", 36, "#ffffff")
    for mark in (0, .5, 1):
        text(draw, (left+mark*width-10, top+373), f"{mark:.1f}", 23, MUTED)
    text(draw, (1065, 233), f"{metrics['ahead']} / {metrics['folds']}", 83, BLUE)
    text(draw, (1068, 344), "tasks ahead of elapsed time", 29)
    for i in range(metrics["folds"]):
        x = 1071 + (i % 12) * 33
        y = 417 + (i // 12) * 38
        draw.ellipse((x, y, x+23, y+23), fill=BLUE if i < metrics["ahead"] else "#bcc9d6")
    text(draw, (1068, 527), f"Mean AUROC  {record['auroc_mean_fold']:.3f}", 31, MUTED)
    text(draw, (68, 826), "Simulator-projected crops · familiar scenes · threshold labels from other folds", 25, MUTED)
    print(f"OPEN v2 strict model / elapsed = {metrics['model']:.6f} / {metrics['elapsed']:.6f}")
    save(page, "open-v2-headline.png")


if __name__ == "__main__":
    opening()
    ground_truth_failure()
    main_result()
