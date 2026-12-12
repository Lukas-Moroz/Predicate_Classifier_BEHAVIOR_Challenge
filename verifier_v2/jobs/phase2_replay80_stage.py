"""Stage only the task-80 development episode that passed the raw-state preflight."""
import json
from pathlib import Path
import sys

import pandas as pd

request = Path(sys.argv[1])
root = request.parent
v = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(v / "overnight/open_v3/scripts"))
import fetch_task as fetch
from extract_states import main as extract_states

fetch.HERE = root
task, raw_id, chunk = 80, 800010, "chunk-080"
raw = root / "raw/rawdata/task-0080/episode_00800010.hdf5"
raw.parent.mkdir(parents=True, exist_ok=True)
if not raw.is_symlink():
    raw.symlink_to(v / "coverage/raw_scan/rawdata/task-0080" / raw.name)
assert raw.stat().st_size > 0
index = pd.read_parquet(fetch.get("demos", f"meta/episodes/{chunk}/file-000.parquet"))
matches = index.loc[index.raw_episode_id.eq(raw_id)]
assert len(matches) == 1, raw_id
episode = matches.iloc[0]
fetch.get("demos", episode.annotation_path)
for key, suffix in (("data", "parquet"), (fetch.VK, "mp4"), (fetch.DK, "mp4")):
    file_index = int(episode[f"{key}/file_index"])
    fetch.get("demos", f"{key}/{chunk}/file-{file_index:03d}.{suffix}")
state = root / "states" / f"{raw_id:08d}.npz"
state.parent.mkdir(exist_ok=True)
if not state.is_file():
    temporary_state = state.with_suffix(".tmp.npz")
    extract_states(str(raw), str(temporary_state))
    temporary_state.rename(state)
spec = json.loads((v / "coverage/replay_specs.json").read_text())[str(task)]
assert not spec["wildcard_pairs"]
manifest = {
    "task": task,
    "name": spec["name"],
    "scene": "restaurant_diner",
    "raw": str(raw),
    "media_root": str(root),
    "pairs": spec["pairs"],
}
temporary_request = request.with_suffix(".tmp")
temporary_request.write_text(json.dumps(manifest, indent=2) + "\n")
temporary_request.rename(request)
print(f"Ready: task {task}, raw episode {raw_id}, published episode {episode.episode_index}")
