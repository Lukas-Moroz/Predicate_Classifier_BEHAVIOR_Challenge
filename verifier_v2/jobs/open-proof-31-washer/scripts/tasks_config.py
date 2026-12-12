"""Task selection for coverage/open_v3 (2026-12-02): every OPEN task of data_open_v2 (28) + tasks 14 (fridge petcxr) and
33 (bottom_cabinet_no_top gjrero), whose open targets include a handled category, at up to 20 episodes per task.
All tasks are built fresh by the data_open_v2 pipeline (incl. the 6 tasks that came from ../data in v2).
Splits are assigned by assemble_v3.py: episodes already in train_sets/open_v2 keep their split; new episodes of the
held-out tasks (11, 82, 83, 86) -> test_heldout_task; all other new episodes -> train."""
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
OPEN_V2_TASKS = [2, 3, 8, 11, 12, 17, 24, 25, 40, 41, 43, 45, 46, 47, 48, 49, 50, 51, 62, 64, 67, 70, 72, 82, 83, 86, 91, 95]
NEW_TASKS = OPEN_V2_TASKS + [14, 33]
EPISODES = {}
DEFAULT_EPISODES = int(__import__("os").environ.get("OPEN_V3_EPISODES", "20"))
HELDOUT_NEW = [11, 23, 52, 76, 79, 82, 83, 84, 85, 86, 87, 88, 89, 96]
EXISTING = []
def n_eps(t): return EPISODES.get(t, DEFAULT_EPISODES)
