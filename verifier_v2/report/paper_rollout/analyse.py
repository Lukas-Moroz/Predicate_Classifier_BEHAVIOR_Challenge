"""Retrospective episode metrics using only paired v3 scores and logged BDDL truth."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

V = Path(__file__).resolve().parents[2]
ROOT = V / "rollout_eval"
KEY = ["run", "episode"]
SCORES = ("oracle_v3_v3joint_thrv2", "detector_v3_v3joint_thrv2")
COLS = [*KEY, "sample_id", "task_id", "step", "atom_key", "label", "pred",
        "visible_scored", "latch_3_0.5"]


def conjunction(panel):
    return pd.Series(np.select([panel.eq(0).any(axis=1), panel.eq(1).all(axis=1)],
                               [0, 1], default=-1), index=panel.index)


def check_atoms(task, atoms):
    prefix, count = {0: ("toggled_on(", 1), 1: ("inside(", 3)}[task]
    assert len(set(atoms)) == count and all(atom.startswith(prefix) for atom in atoms), atoms


def per_episode(data, metadata):
    for (run, episode), rows in data.groupby(KEY, sort=False):
        meta = metadata.loc[run, episode]
        if meta.task_id == 25:
            continue
        atoms = json.loads(meta.atoms)
        check_atoms(meta.task_id, atoms)
        assert set(rows.atom_key) == set(atoms)
        panels = {col: rows.pivot(index="step", columns="atom_key", values=col).sort_index()
                  for col in ("label", "pred", "visible_scored", "latch_3_0.5")}
        truth = conjunction(panels["label"])
        assert int(truth.index[-1]) == meta.last_step
        visible = panels["visible_scored"].fillna(False)
        instantaneous = panels["pred"].where(visible)
        final5 = instantaneous.tail(5).mean()
        majority = final5.gt(0.5).where(final5.notna() & final5.ne(0.5))
        latch = panels["latch_3_0.5"].where(visible.cummax())
        record = {
            "run": run, "episode": episode, "task": meta.task,
            "sim_success": int(meta.success), "final_truth": int(truth.iloc[-1]),
            "last_step": int(meta.last_step), "final_frame": int(conjunction(instantaneous).iloc[-1]),
            "final_five": int(conjunction(majority.to_frame().T).iloc[0]),
        }
        for rule, panel in (("frame", instantaneous), ("latch", latch)):
            done = conjunction(panel)
            positives = done.index[done.eq(1)]
            step = int(positives[0]) if len(positives) else None
            record.update({
                f"{rule}_stop": step,
                f"{rule}_stop_truth": None if step is None else int(truth.loc[step]),
                f"{rule}_steps_remaining": None if step is None else int(meta.last_step - step),
            })
        yield record


def transitions(source, tasks):
    data = json.loads((ROOT / "scores" / source / "per_episode_atom.json").read_text())
    for atom in data:
        task = tasks.loc[atom["run"], atom["episode"]].task
        for event in atom["transitions_per_frame"]:
            if event["kind"] != "on":
                continue
            delay = event["delay_steps"]
            prior = event["state_before_transition"]
            if prior == 1:
                outcome = "already_positive"
            elif delay is None:
                outcome = "missed"
            elif prior is None:
                outcome = "prior_unknown"
            else:
                outcome = "detected"
            yield {"task": task, "predicate": atom["predicate"], "run": atom["run"],
                   "episode": atom["episode"], "atom": atom["args"], "step": event["step"],
                   "outcome": outcome, "delay_steps": delay}


def summarize(episodes, events):
    result = []
    for task, rows in episodes.groupby("task"):
        y = rows.sim_success
        item = {"task": task, "episodes": len(rows), "successes": int(y.sum()),
                "truth_known": int(rows.final_truth.ge(0).sum()),
                "truth_disagreements": int((rows.final_truth.ge(0) & rows.final_truth.ne(y)).sum())}
        for key in ("final_frame", "final_five"):
            p = rows[key]
            item[key] = {"tp": int((p.eq(1) & y.eq(1)).sum()),
                         "fp": int((p.eq(1) & y.eq(0)).sum()),
                         "tn": int((p.eq(0) & y.eq(0)).sum()),
                         "fn": int((p.eq(0) & y.eq(1)).sum()),
                         "abstain_success": int((p.eq(-1) & y.eq(1)).sum()),
                         "abstain_failure": int((p.eq(-1) & y.eq(0)).sum())}
        for rule in ("frame", "latch"):
            step = rows[f"{rule}_stop"]
            truth = rows[f"{rule}_stop_truth"]
            remaining = rows[f"{rule}_steps_remaining"]
            hit = truth.eq(1)
            item[f"{rule}_stop"] = {
                "true": int(hit.sum()), "false": int(truth.eq(0).sum()),
                "unknown": int(truth.eq(-1).sum()), "none": int(step.isna().sum()),
                "false_on_eventual_success": int((truth.eq(0) & y.eq(1)).sum()),
                "failed_without_signal": int((step.isna() & y.eq(0)).sum()),
                "true_before_terminal": int((hit & remaining.gt(0)).sum()),
                "median_steps_remaining_true": None if not hit.any() else float(remaining[hit].median()),
            }
        result.append(item)
    event_result = []
    for (task, predicate), rows in events.groupby(["task", "predicate"]):
        counts = rows.outcome.value_counts()
        detected = rows.delay_steps[rows.outcome.eq("detected")]
        event_result.append({"task": task, "predicate": predicate, "events": len(rows),
                             **{key: int(counts.get(key, 0)) for key in
                                ("detected", "already_positive", "missed", "prior_unknown")},
                             "median_delay_steps": None if detected.empty else float(detected.median())})
    return {"endpoints_and_stopping": result, "positive_transitions": event_result}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    metadata = pd.read_parquet(ROOT / "tables/oracle_v3/episodes.parquet").set_index(KEY)
    assert len(metadata) == 85 and metadata.index.is_unique and metadata.done.all()
    assert metadata["success"].notna().all()
    paired = None
    results = {}
    args.output.mkdir()
    for source in SCORES:
        data = pd.read_parquet(ROOT / "scores" / source / "per_frame.parquet", columns=COLS)
        data = data.sort_values("sample_id").reset_index(drop=True)
        identity = data[[*KEY, "sample_id", "task_id", "step", "atom_key", "label", "visible_scored"]]
        if paired is None:
            paired = identity
        else:
            pd.testing.assert_frame_equal(paired, identity)
        assert data.sample_id.is_unique and int(data.visible_scored.sum()) == 159640
        episodes = pd.DataFrame(per_episode(data, metadata))
        assert len(episodes) == 84
        events = pd.DataFrame(transitions(source, metadata))
        episodes.to_csv(args.output / f"{source}_episode.csv", index=False)
        events.to_csv(args.output / f"{source}_events.csv", index=False)
        results[source] = summarize(episodes, events)
    with (args.output / "summary.json").open("x") as handle:
        json.dump(results, handle, indent=2, allow_nan=False)
        handle.write("\n")


if __name__ == "__main__":
    main()
