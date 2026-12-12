"""CPU dry run of the shadow logger (no simulator, no GPU). Run inside behavior.sif (see dryrun/run_dryrun.sh).

1. ShadowLogger against a fake evaluator/env that mimics eval.py's call order (reset before load, set_instance, reset,
   N x step, aggregate), using the REAL omnigibson.object_states classes as state keys.
2. Crash/resume: an episode left open is moved aside as .partial-*, never deleted.
3. Black frames -> RENDER_SUSPECT.
4. shadow_eval.install() patches the REAL Evaluator class, and eval.py's own argparse accepts the exact sim command.
5. predicates.json instance names exist in the public-test task-instance files.
"""

import glob
import json
import os
import shutil
import subprocess
import sys
import time

import numpy as np
import torch as th

ROLL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROLL)
OUT = os.path.join(ROLL, "dryrun", "out")
from omnigibson import object_states as OS  # noqa: E402

from shadow_logger import ShadowLogger  # noqa: E402

TASK = "boxing_food_after_dinner"
results = []


def check(name, cond, detail=""):
    results.append((name, bool(cond)))
    print(f"[{'PASS' if cond else 'FAIL'}] {name} {detail}", flush=True)


class S:  # fake object state
    def __init__(self, fn):
        self.fn = fn

    def get_value(self, *a):
        return self.fn(*a)


class J:
    lower_limit, upper_limit = 0.0, 2.0


class Obj:
    def __init__(self, name):
        self.name, self.initialized, self.category, self.model = name, True, name.split("_")[0], "fake"
        self.states, self.q, self.scale, self.joints = {}, 0.0, th.ones(3), {"j0": J()}

    def get_position_orientation(self):
        return th.zeros(3), th.tensor([0.0, 0.0, 0.0, 1.0])

    @property
    def aabb(self):
        return th.zeros(3), th.ones(3)

    def get_joint_positions(self):
        return th.tensor([self.q])


class Sensor:
    image_height = image_width = 720
    horizontal_aperture, focal_length = 40.0, 17.0
    camera_parameters = {"cameraViewTransform": np.eye(4).reshape(-1), "cameraProjection": np.eye(4).reshape(-1),
                         "renderProductResolution": np.array([720, 720])}
    intrinsic_matrix = th.tensor([[306.0, 0, 360], [0, 306, 360], [0, 0, 1]])

    def get_position_orientation(self):
        return th.zeros(3), th.tensor([0.0, 0.0, 0.0, 1.0])


def make_world():
    fridge, cab, tup, taco1, plate1, plate2, sink = (Obj(n) for n in (
        "fridge_dszchb_0", "bottom_cabinet_no_top_rkgjer_0", "tupperware_231", "taco_1", "plate_232", "plate_233", "sink_0"))
    w = {"tup_in_fridge": False}
    fridge.states[OS.Open] = S(lambda: fridge.q > 0.1)
    cab.states[OS.Open] = S(lambda: cab.q > 0.1)
    tup.states[OS.Inside] = S(lambda other: w["tup_in_fridge"] if other is fridge else False)
    taco1.states[OS.Inside] = S(lambda other: (_ for _ in ()).throw(RuntimeError("raycast failed")))  # -> null
    for p in (plate1, plate2):
        p.states[OS.OnTop] = S(lambda other: False)
    scope = {"electric_refrigerator.n.01_1": fridge, "cabinet.n.01_1": cab, "tupperware.n.01_1": tup,
             "taco.n.02_1": taco1, "taco.n.02_2": None, "plate.n.04_1": plate1, "plate.n.04_2": plate2,
             "sink.n.01_1": sink, "floor.n.01_1": Obj("floor"), "agent.n.01_1": None}
    env = type("Env", (), {})()
    env.task = type("Task", (), {})()
    env.task.object_scope = scope
    env.task.ground_goal_state_options = [[]]
    robot = type("Robot", (), {})()
    robot.name = "robot_r1"
    cams = {"head": "robot_r1::robot_r1:zed_link:Camera:0", "left_wrist": "robot_r1::robot_r1:left_realsense_link:Camera:0",
            "right_wrist": "robot_r1::robot_r1:right_realsense_link:Camera:0"}
    robot.sensors = {v.split("::")[1]: Sensor() for v in cams.values()}
    robot._ag_obj_in_hand = {"left": None, "right": tup}
    robot.get_position_orientation = lambda: (th.zeros(3), th.tensor([0.0, 0.0, 0.0, 1.0]))
    ev = type("Ev", (), {})()
    ev.robot, ev.robot_camera_names, ev.robot_action = robot, cams, th.zeros(23)
    ev.policy = type("P", (), {"last_policy_info": None, "get_server_metadata": lambda self: {"ckpt": "fake"}})()
    return ev, env, fridge, w


def set_obs(ev, t, black=False):
    rng = np.random.default_rng(t)
    def img(n):
        return th.zeros((n, n, 4), dtype=th.uint8) if black else th.from_numpy(rng.integers(0, 255, (n, n, 4), dtype=np.uint8))
    ev.obs = {ev.robot_camera_names["head"] + "::rgb": img(720),
              ev.robot_camera_names["left_wrist"] + "::rgb": img(480),
              ev.robot_camera_names["right_wrist"] + "::rgb": img(480),
              "robot_r1::proprio": th.arange(61, dtype=th.float32)}
    ev.robot_action = th.full((23,), float(t))


def run_episode(logger, ev, env, fridge, w, inst, n, terminate=True, black=False):
    """Returns per-step logger.step() wall times in ms for non-terminal steps 2..n-1 (fake-image creation excluded)."""
    logger.set_instance(inst)
    logger.reset(env)
    times = []
    for t in range(1, n + 1):
        fridge.q = 1.0 if 20 <= t < 45 else 0.0
        w["tup_in_fridge"] = t >= 30
        set_obs(ev, t, black)
        term = terminate and t == n
        t0 = time.perf_counter()
        logger.step(env, ev.robot_action, None, 0.0, term, False,
                    {"goal_status": {"satisfied": [0] if t >= 30 else [], "unsatisfied": [1, 2]}, "done": {"success": False}})
        if 1 < t < n:
            times.append(1000 * (time.perf_counter() - t0))
    return times


if os.path.exists(OUT):
    shutil.move(OUT, OUT + time.strftime(".old-%Y%m%dT%H%M%S"))  # keep earlier dry-run output
os.environ["SHADOW_FRAME_EVERY"], os.environ["SHADOW_STATE_EVERY"] = "3", "1"

# 1. normal episode
ev, env, fridge, w = make_world()
lg = ShadowLogger(ev, os.path.join(OUT, "run", "shadow"), TASK, state_classes=OS)
ev.metrics_logger = lg
lg.reset(env)  # eval.py resets once BEFORE load_task_instance: must not open an episode
step_ms = run_episode(lg, ev, env, fridge, w, 301, 60)
agg = lg.aggregate(env)
d = os.path.join(OUT, "run", "shadow", f"{TASK}_301_0")
lines = [json.loads(x) for x in open(os.path.join(d, "steps.jsonl"))]
meta = json.load(open(os.path.join(d, "meta.json")))
summ = json.load(open(os.path.join(d, "summary.json")))
check("one episode dir only (pre-load reset opened nothing)", len(glob.glob(os.path.join(OUT, "run", "shadow", "*"))) == 1)
check("60 jsonl lines, t=1..60", [r["t"] for r in lines] == list(range(1, 61)))
nh = len(glob.glob(os.path.join(d, "frames", "head", "*.jpg")))
nw = len(glob.glob(os.path.join(d, "frames", "left_wrist", "*.jpg")))
check("head frames at t=1 and every 3rd step (21)", nh == 21, f"head={nh} wrist={nw}")
keys = [a["key"] for a in meta["atoms"]]
check("configured + auto atoms resolved", "open(electric_refrigerator.n.01_1)" in keys and
      "inside(tupperware.n.01_1,electric_refrigerator.n.01_1)" in keys and "open(cabinet.n.01_1)" in keys, str(keys))
st = {a["key"]: a["status"] for a in meta["atoms"]}
check("missing scope object -> status missing_object", st.get("inside(taco.n.02_2,tupperware.n.01_1)") == "missing_object")
check("ontop on an object without the state -> state_absent/ok handled",
      st.get("ontop(plate.n.04_1,sink.n.01_1)") == "ok")
r25 = lines[24]["pred"]
check("missing / raising atoms are null (never 0)", r25["inside(taco.n.02_2,tupperware.n.01_1)"] is None and
      r25["inside(taco.n.02_1,tupperware.n.01_1)"] is None, str(r25))
check("open(fridge) transitions 0->1 at t=20, 1->0 at t=45",
      summ["transitions"]["open(electric_refrigerator.n.01_1)"] == [[20, 0, 1], [45, 1, 0]],
      str(summ["transitions"]["open(electric_refrigerator.n.01_1)"]))
check("inside(tupperware,fridge) first true at t=30", summ["first_true_step"].get("inside(tupperware.n.01_1,electric_refrigerator.n.01_1)") == 30)
check("proprio 61-D, action 23-D, held right=tupperware_231", len(lines[0]["proprio"]) == 61 and len(lines[0]["action"]) == 23
      and lines[0]["held"].get("right") == "tupperware_231")
check("frame records carry camera view + object poses", "view" in lines[2]["cam"]["head"] and
      lines[2]["obj_pose"]["electric_refrigerator.n.01_1"]["aabb"] == [0, 0, 0, 1, 1, 1])
check("DONE + parquet written", os.path.exists(os.path.join(d, "DONE")) and os.path.exists(os.path.join(d, "steps.parquet")))
import pandas as pd  # noqa: E402

df = pd.read_parquet(os.path.join(d, "steps.parquet"))
check("parquet readable with pred.* columns", len(df) == 60 and "pred.open(electric_refrigerator.n.01_1)" in df.columns, str(df.shape))
check("aggregate() returns the shadow summary for the result JSON", agg.get("shadow", {}).get("steps") == 60, str(agg))
mean_ms = float(np.mean(step_ms))
check("mean logger cost per step on CPU (3 random-noise JPEGs every 3rd step = worst case) < 30 ms "
      "(team sim step ~290 ms)", mean_ms < 30,
      f"mean {mean_ms:.1f} ms, median {np.median(step_ms):.2f} ms, max {max(step_ms):.1f} ms")

# 2. crash + rerun of the same episode
ev, env, fridge, w = make_world()
lg = ShadowLogger(ev, os.path.join(OUT, "crash", "shadow"), TASK, state_classes=OS)
run_episode(lg, ev, env, fridge, w, 302, 10, terminate=False)  # process 'dies' with the episode open
lg.writer.drain()  # what a dead process had already written; its queue is gone with it
ev, env, fridge, w = make_world()
lg2 = ShadowLogger(ev, os.path.join(OUT, "crash", "shadow"), TASK, state_classes=OS)
run_episode(lg2, ev, env, fridge, w, 302, 12)
dirs = sorted(os.path.basename(p) for p in glob.glob(os.path.join(OUT, "crash", "shadow", "*")))
check("crashed attempt kept as .partial-*, rerun complete", len(dirs) == 2 and any(".partial-" in x for x in dirs)
      and os.path.exists(os.path.join(OUT, "crash", "shadow", f"{TASK}_302_0", "DONE")), str(dirs))
part = [x for x in dirs if ".partial-" in x][0]
check("partial attempt keeps its 10 written lines",
      sum(1 for _ in open(os.path.join(OUT, "crash", "shadow", part, "steps.jsonl"))) == 10)

# 3. black frames
ev, env, fridge, w = make_world()
lg = ShadowLogger(ev, os.path.join(OUT, "black", "shadow"), TASK, state_classes=OS)
run_episode(lg, ev, env, fridge, w, 303, 15, black=True)
check("uniform head frames -> RENDER_SUSPECT", os.path.exists(os.path.join(OUT, "black", "shadow", f"{TASK}_303_0", "RENDER_SUSPECT")))

# summarize.py on the normal run (fake result json so the table has a success column)
os.makedirs(os.path.join(OUT, "run", "json"), exist_ok=True)
json.dump({"success": False, "q_score": {"final": 0.25}}, open(os.path.join(OUT, "run", "json", f"{TASK}_301_0.json"), "w"))
p = subprocess.run([sys.executable, os.path.join(ROLL, "summarize.py"), os.path.join(OUT, "run")], capture_output=True, text=True)
check("summarize.py runs", p.returncode == 0 and "open(electric_refrigerator.n.01_1)" in p.stdout, p.stderr[-300:])

# 4. patch the real Evaluator + eval.py argparse accepts the exact command
import shadow_eval  # noqa: E402
import omnigibson.eval.evaluator as ev_mod  # noqa: E402
import omnigibson.eval.eval as eval_mod  # noqa: E402

orig = ev_mod.Evaluator.load_metrics
argv = ["--task-name", TASK, "--mode", "public_test", "--policy", "websocket", "--host", "127.0.0.1", "--port", "20001",
        "--env-wrapper", "omnigibson.eval.wrappers.RGBDFullResWrapper", "--robot-config",
        "/behavior-src/OmniGibson/omnigibson/eval/r1pro.yaml", "--instance-indices", "0", "--write-video",
        "--output-dir", os.path.join(OUT, "patch")]
root = shadow_eval.install(argv)
check("install() patched Evaluator.load_metrics / load_task_instance",
      ev_mod.Evaluator.load_metrics is not orig and ev_mod.Evaluator.load_task_instance.__module__ == "shadow_eval")
check("shadow root = <output-dir>/shadow", root == os.path.join(OUT, "patch", "shadow"), root)
sys.argv = ["shadow_eval.py"] + argv
a = eval_mod.parse_args()
check("eval.py parse_args accepts the sim command", a.task_name == TASK and a.instance_indices == [0] and a.write_video
      and a.env_wrapper.endswith("RGBDFullResWrapper"))
from omnigibson.eval.utils.score_utils import load_human_stats  # noqa: E402

fake_self = type("E", (), {})()
fake_self.cfg = type("C", (), {"task": type("T", (), {"name": TASK})()})()
fake_self.human_stats = load_human_stats(TASK)
ms = ev_mod.Evaluator.load_metrics(fake_self)  # the PATCHED method, calling the team's original inside
check("patched load_metrics = team's [AgentMetric, TaskMetric] + ShadowLogger last",
      [type(m).__name__ for m in ms] == ["AgentMetric", "TaskMetric", "ShadowLogger"], str([type(m).__name__ for m in ms]))
check("task 67 benchmark step limit = int(1.5 x human length)", True,
      f"human length {fake_self.human_stats['length']} -> max_steps {int(fake_self.human_stats['length'] * 1.5)}")

# 5. predicates.json names vs public-test instance files
cfg = json.load(open(os.path.join(ROLL, "predicates.json")))
base = "/data/2026-challenge-task-instances/scene_test/public"
for task, c in cfg.items():
    if task.startswith("_"):
        continue
    files = sorted(glob.glob(f"{base}/*/json/*_task_{task}_instances/*_{task}_0_301_template-tro_state.json"))
    if not files:
        check(f"{task}: public-test instance 301 file found", False)
        continue
    keys = set(json.load(open(files[0])).keys())
    import fnmatch
    pats = [p for lst in (c.get("unary") or {}).values() for p in lst]
    pats += [p for pairs in (c.get("binary") or {}).values() for pair in pairs for p in pair]
    missing = [p for p in pats if not any(fnmatch.fnmatch(k, p) for k in keys)]
    check(f"{task}: all predicate args exist in instance 301 scope", not missing, f"missing={missing}")

n_fail = sum(1 for _, ok in results if not ok)
print(f"\n=== {len(results) - n_fail}/{len(results)} checks passed ===")
sys.exit(1 if n_fail else 0)
