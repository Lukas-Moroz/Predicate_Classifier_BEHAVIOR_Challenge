"""Check the shared Parquet schema, whole-episode splits, and RGB crop decoding."""
import argparse
from collections import Counter
import json
from pathlib import Path
import sys

import pandas as pd
import pyarrow.parquet as pq
from PIL import Image, ImageDraw, ImageOps

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "model"))
from common import decode_frames, load_samples  # noqa: E402


def verify_trajectories(path):
    entries = [json.loads(line) for line in path.read_text().splitlines() if line.startswith("{")]
    targets = [row for row in entries if row.get("role") == "target"]
    assert len(targets) == 32 and all(row["first"] == 0 and row["last"] == 1 for row in targets)
    by_phase = Counter()
    for task in (67, 70, 85):
        data = HERE if task == 85 else HERE.parent / "data"
        demos = data / "raw/demos"
        index = pd.read_parquet(demos / f"meta/episodes/chunk-{task:03d}/file-000.parquet").set_index("episode_index")
        for row in (r for r in targets if r["task"] == task):
            annotation = demos / index.loc[row["episode"], "annotation_path"]
            skills = json.loads(annotation.read_text())["skill_annotation"]
            frame = row["transitions"][0] + 2
            skill_names = []
            for skill in skills:
                spans = skill["frame_duration"]
                if not isinstance(spans[0], list):
                    spans = [spans]
                if any(lo <= frame < hi for lo, hi in spans):
                    skill_names.extend(skill["skill_description"])
            by_phase[(task, "|".join(skill_names))] += 1
    print("Target initial false and final true:", len(targets))
    print("First entry phase at assumed RGB offset:", sorted(by_phase.items()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("sheet", type=Path)
    parser.add_argument("--trajectory-log", type=Path)
    args = parser.parse_args()
    if args.trajectory_log:
        verify_trajectories(args.trajectory_log)
    parquet = args.dataset / "samples.parquet"
    open_path = HERE.parent / "data/samples.parquet"
    assert pq.read_schema(parquet).remove_metadata() == pq.read_schema(open_path).remove_metadata()
    table = load_samples(parquet)
    extra = pd.read_parquet(args.dataset / "samples_extra.parquet")
    assert table.sample_id.equals(extra.sample_id)
    assert {67, 70, 85} <= set(table.task_id)
    assert set(table.loc[table.split == "test_heldout_task", "task_id"]) == {85}
    assert (table.loc[table.task_id == 85, "split"] == "test_heldout_task").all()
    assert (table.label == -1).equals(
        table["flags"].astype(bool) & table["flags"].ne("relabeled_hard")
    )
    assert extra.cavity_margin_m.notna().all()
    assert table.loc[~extra.visible, "label"].eq(-1).all()
    assert table.groupby("episode_id").split.nunique().eq(1).all()
    assert set(table.predicate) == {"inside"}
    assert set(table.crop_source) == {"sim_projected"}
    assert (table.args.str.count(",") == 1).all()
    assert ((table.label == -1) | (table.label == extra.label_geometry)).all()
    assert ((table.label == -1) | extra.visible).all()
    open_splits = pd.read_parquet(open_path, columns=["task_id", "episode_id", "split"]).drop_duplicates()
    splits = table[["task_id", "episode_id", "split"]].drop_duplicates()
    shared = splits.merge(open_splits, on=["task_id", "episode_id"], validate="1:1")
    assert shared.split_x.equals(shared.split_y)
    print(splits.groupby(["task_id", "split"]).episode_id.apply(list).to_string())
    print(table.groupby(["task_id", "split", "label"]).size().unstack(fill_value=0).to_string())
    print(table.groupby([extra.role, "label"]).size().unstack(fill_value=0).to_string())

    known = table[table.label.isin([0, 1])].join(extra[["item_depth_hits", "item_depth_rays"]])
    known["item_qc"] = known.item_depth_hits / known.item_depth_rays
    assert known.groupby(["task_id", "split"]).label.nunique().eq(2).all()
    diverse = known.sort_values("item_qc", ascending=False).drop_duplicates(["task_id", "label", "episode_id"])
    selected = diverse.groupby(["task_id", "label"], sort=True).head(3)
    chosen = selected.sort_values(["task_id", "label", "episode_id", "frame"]).reset_index(drop=True)
    tiles = {}
    for path, group in chosen.groupby("video_path"):
        for frame, rgb in decode_frames(path, group.frame.tolist()):
            for idx, row in group[group.frame == frame].iterrows():
                box = [int(row[c]) for c in ["crop_x0", "crop_y0", "crop_x1", "crop_y1"]]
                tile = Image.new("RGB", (250, 195), "#191c20")
                crop = Image.fromarray(rgb).crop(box)
                preview = ImageOps.contain(crop, (250, 165))
                tile.paste(preview, ((250 - preview.width) // 2, 0))
                draw = ImageDraw.Draw(tile)
                draw.text((5, 166), f"{row.task_id} / {row.episode_id}  frame {frame}  label {row.label}", fill="white")
                draw.text((5, 180), row.query_text, fill="white")
                tiles[idx] = tile
    assert len(tiles) == len(chosen)
    sheet = Image.new("RGB", (750, 195 * ((len(tiles) + 2) // 3)), "#191c20")
    for i, tile in tiles.items():
        sheet.paste(tile, (250 * (i % 3), 195 * (i // 3)))
    sheet.save(args.sheet)
    print(json.dumps(dict(rows=len(table), cross_dataset_split_matches=len(shared), rgb_crops_checked=len(tiles))))


if __name__ == "__main__":
    main()
