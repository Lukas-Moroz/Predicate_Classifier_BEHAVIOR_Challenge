# Research Anchor v2 — Visual Verification of BDDL Predicates

**Date:** 2026-11-30. **Status:** active. Supersedes the scope of `RESEARCH_ANCHOR.md` v1.0, which is preserved unchanged.
**Origin:** the one-page `ICS691C Project Proposal.pdf`, narrowed to what can be finished by the deadlines.

## Deadlines
- Presentation: Thursday 2026-12-03, morning.
- Two papers: about 2026-12-10.

## Research questions
**Primary:** Can a frozen-SigLIP classifier, given a robot camera image and a natural-language BDDL query (e.g. "the fridge is open"), predict whether the predicate is true, and does it generalize to tasks it was not trained on?

**Secondary (future work unless time allows):** Can those predictions identify successful and unsuccessful phase transitions during π0.5 execution?

## The model
```
"open the fridge door"   --lookup table-->   open(fridge)   -->   "the fridge is open"
image crop of fridge  --frozen SigLIP image encoder-->  img_emb ┐
"the fridge is open"  --frozen SigLIP text encoder -->  txt_emb ┴--> small MLP --> P(true)
```
- One shared model for all queries. The query changes; the weights don't.
- `not open(x)` is 1 − P(open(x)), not a separate model.
- Language → BDDL is a lookup (`research_gap_audit/PHASE_PREDICATE_MAPPING.csv`), not a research contribution.
- Crops are simulator-projected for now. That is an oracle-grounding upper bound and must be labeled as such.

## Data and labels
- Public BEHAVIOR-1K 2026 challenge demos + raw recordings (Hugging Face). No GCS, no rollouts.
- `open` labels are computed offline from recorded joint angles with the OmniGibson rule (any joint > lower + 5% of range). This needs no simulator replay.
- Demos contain both states around every open/close action, so they give true and false labels.
- `inside` / `ontop` need simulator replay (contacts for `ontop`; OmniGibson 3.8 vs 3.9 mismatch). Stretch goal only.
- Unknown or uncertain samples are labeled −1, never silently turned into false.

## Evaluation
- Splits by whole episode. One entire task is held out.
- Metrics: balanced accuracy, AUROC, F1 per split, task and category. Bootstrap over episodes.
- Baselines: majority, elapsed time, task phase (time and phase are never model inputs), zero-shot SigLIP, linear head.
- Key point: on a single task, phase alone predicts `open` at 0.94 balanced accuracy (cabinet pilot). Only held-out-task results can show real visual recognition.

## Milestone
> One SigLIP classifier, trained on several tasks, tells open from closed on a task it never saw, better than guessing from timing.

A failure is a reportable result if the reason is clear.

## Explicitly out of scope now
HG-DAgger integration, recovery policies, Stage 1 oracle/sham rollouts, GCS snapshot work, grasp mechanics, a BDDL execution engine, non-privileged object detection, new audits of all 100 tasks. Earlier work in `research_gap_audit/` etc. is preserved and can be cited (notably: privileged outcome-gated advancement already ran, 0/394 full-task successes, and the team concluded the follower policy is the bottleneck).

## Where the work lives
- `verifier_v2/` — current implementation (`encoder/`, `data/`, `model/`). Claude Code builds it at the user's request.
- `predicate_training_pilot/` — Codex's cabinet pilot (task 0008). Read-only for verifier_v2.
- GPU jobs: prepared and CPU-verified on the dev node; the user submits them from a KOA login shell (`verifier_v2/model/SUBMIT.md`).
