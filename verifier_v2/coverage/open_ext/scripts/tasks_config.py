"""Task selection for data_open_v2 (decided 2026-11-30 from evidence/open_skill_inventory.jsonl + BDDL coverage).
NEW tasks = open/close-annotated tasks whose articulated target is fridge / microwave / top|bottom cabinet (the
categories the pipeline handles). EXISTING tasks (2, 8, 11, 25, 67, 70) are taken unchanged from ../data/."""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
NEW_TASKS = [3, 40, 49, 51, 12, 17, 41, 43, 45, 46, 47, 48, 24, 50, 62, 64, 82, 83, 86, 72, 91, 95]
# tasks that also have rows in data_relational/ (first 8 episodes there): use the same 8 episodes so splits are inherited
EPISODES = {50: 8, 62: 8, 91: 8}
DEFAULT_EPISODES = 6
HELDOUT_NEW = [82, 83, 86]   # whole Rs_int scene (unseen scene) held out; task 11 stays held out
EXISTING = [2, 8, 11, 25, 67, 70]
def n_eps(t): return EPISODES.get(t, DEFAULT_EPISODES)
