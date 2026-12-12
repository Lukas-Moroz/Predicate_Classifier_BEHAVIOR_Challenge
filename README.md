# Predicate Classifier for the BEHAVIOR Challenge

**Can a predicate classifier trained only on human demonstrations pick the better of several robot attempts?**

This repository holds the code, job scripts, notes and frozen results of an ECE 605 final project (University of
Hawaiʻi at Mānoa, Fall 2026). The project trains a lightweight visual classifier of BDDL goal predicates
(`inside`, `open`, `toggled_on`, …) on BEHAVIOR-1K demonstrations, labelled from recorded simulator state. It then
uses the classifier to choose among K = 3 attempts of a π0.5 policy on six household tasks, without the simulator's
success signal.

**Final report:** [`ECE605_Final_Report.pdf`](ECE605_Final_Report.pdf)

## Main result (frozen 2026-12-09)

Best of 3, object crops from simulator poses, SigLIP so400m encoder. *Random* is the expected q of a random attempt,
*Classifier* the q of the attempt the classifier picks, and *Perfect* the best attempt's q (q = the benchmark's
partial-progress score). Intervals are 95% paired bootstrap intervals over scenes.

| Task | Scenes | Random | Classifier | Perfect | Classifier − Random [95% CI] | Gap closed |
|---|---|---|---|---|---|---|
| Preparing lunch box | 20 | 0.269 | 0.361 | 0.425 | +0.092 [+0.031, +0.156] | 59% |
| Picking up toys | 20 | 0.292 | 0.467 | 0.500 | +0.175 [+0.097, +0.261] | 84% |
| Picking up trash | 20 | 0.161 | 0.333 | 0.333 | +0.172 [+0.094, +0.256] | 100% |
| Sorting vegetables | 10 | 0.190 | 0.308 | 0.315 | +0.118 [+0.056, +0.188] | 94% |
| Collecting children's toys | 10 | 0.486 | 0.621 | 0.643 | +0.136 [+0.081, +0.190] | 86% |
| Turning on radio | 20 | 0.300 | 0.300 | 0.550 | +0.000 | 0% |

These results come with caveats:
- An image-free rule that checks 2D box geometry from the same simulator poses does as well as the classifier.
- The classifier fails on the `toggled_on` (radio) task.
- The end-of-episode frame rule was chosen after seeing the data; the pre-registered rule is reported alongside it.
- With crops from an open-vocabulary detector (OWLv2) at its pre-selected threshold, the gain is no longer
  distinguishable from zero. Object localization, not predicate recognition, is the bottleneck.

All numbers, tables and checks: [`verifier_v2/bestofk/final/results/`](verifier_v2/bestofk/final/results/)
(start with `ORACLE_so400m.md`, `DET_so400m.md` and `CHECKS.md`).

## Where to look

| What | Path |
|---|---|
| Final Best-of-K pipeline (one script regenerates every number, table and figure) | [`verifier_v2/bestofk/final/`](verifier_v2/bestofk/final/) — `run_final.sh`, `final_report.py`, `code/` (with SHA-256 sums) |
| Frozen results and self-checks | [`verifier_v2/bestofk/final/results/`](verifier_v2/bestofk/final/results/) |
| Paper sources (LaTeX, tables, figures, generated `numbers.tex`) | [`verifier_v2/bestofk/final/paper/`](verifier_v2/bestofk/final/paper/), report package in [`verifier_v2/bestofk/final/handoff/`](verifier_v2/bestofk/final/handoff/) |
| Implementation Q&A with file:line evidence | [`verifier_v2/bestofk/final/review_answers/ANSWERS.md`](verifier_v2/bestofk/final/review_answers/ANSWERS.md) |
| Best-of-K design and decision log | [`verifier_v2/bestofk/DESIGN.md`](verifier_v2/bestofk/DESIGN.md), [`verifier_v2/bestofk/ONE_PAGER.md`](verifier_v2/bestofk/ONE_PAGER.md) |
| Classifier: SigLIP features + shared MLP head, training and leave-one-task-out evaluation | [`verifier_v2/model/`](verifier_v2/model/) (`train.py`, `experiments/`), deployed head fit in [`verifier_v2/bestofk/fit_plus.py`](verifier_v2/bestofk/fit_plus.py) |
| Labels from demonstrations (predicates from simulator state, projected crops) | [`verifier_v2/data/`](verifier_v2/data/), [`verifier_v2/data_relational/`](verifier_v2/data_relational/), [`verifier_v2/data_state/`](verifier_v2/data_state/), [`verifier_v2/coverage/`](verifier_v2/coverage/) |
| Policy rollouts (π0.5 in OmniGibson) and their scoring | [`verifier_v2/rollout/`](verifier_v2/rollout/), [`verifier_v2/rollout_eval/`](verifier_v2/rollout_eval/), [`verifier_v2/bestofk/score/`](verifier_v2/bestofk/score/) |
| Open-vocabulary detector crops (OWLv2) | [`verifier_v2/grounding/`](verifier_v2/grounding/) |
| Phase 1 report: the verifier as a stopping rule (and why it became a selector) | [`verifier_v2/report/`](verifier_v2/report/) |
| Early audits and pilots (BDDL coverage, predicate implementation, grasp markers, first SigLIP pilot) | top-level folders: `bddl_*`, `predicate_implementation_audit/`, `grasp_*`, `research_gap_audit/`, `predicate_training_pilot/` |

## Project phases
1. **Verifier (late Nov – 3 Dec 2026).** A frozen-SigLIP classifier of `open`, `inside` and `toggled_on`, evaluated
   leave-one-task-out. It ranks predicate states well, but thresholds do not transfer across tasks, so it makes a poor
   stopping rule ([`verifier_v2/report/`](verifier_v2/report/)).
2. **Label scaling (2 – 6 Dec).** Predicate labels for every development task; 14 tasks held out. Final classifier:
   one MLP head shared by 8 predicates, trained on 56 tasks.
3. **Best-of-K selection (6 – 10 Dec).** π0.5 attempts on six tasks (344 scored episodes), simulator-pose crops
   versus detector crops, controls and a K-curve. Results frozen 2026-12-09; the pipeline was finalized 2026-12-10.

## Reproducing
The code ran on the University of Hawaiʻi KOA cluster (Slurm) inside the BEHAVIOR / OmniGibson Apptainer container,
with SigLIP checkpoints from Hugging Face (`google/siglip-so400m-patch14-384`, `google/siglip-base-patch16-384`) and
OWLv2 (`google/owlv2-base-patch16-ensemble`); exact revisions are pinned in the scripts. Absolute paths in the
scripts point to the project's scratch space on KOA.

**Not in this repository** (see `.gitignore`): BEHAVIOR-1K demonstration data, rollout videos and per-episode
JSON, label tables (`*.parquet`), SigLIP feature arrays, model weights, container images and Slurm logs. Together
they are hundreds of gigabytes and stay on the cluster. The final pipeline regenerates every reported number from
those frozen inputs: `STAGE=oracle|det|analysis bash verifier_v2/bestofk/final/run_final.sh`.

## Notes on process
The folders keep the working record of the project as it happened, including planning notes, hand-off documents
between work sessions and superseded experiments. Notes written by AI coding assistants used during the project are
kept and labelled as such (for example `CLAUDE_NOTES.md` and `CODEX_*.md`).
