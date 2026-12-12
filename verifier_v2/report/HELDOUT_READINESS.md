# Held-out evaluation readiness (checked 2026-12-02; NOTHING run)

Held-out tasks (from the `split` column of each train set; labels not read): open_hard -> 11 (23,713 rows); inside_v2 -> 85 (3,445);
toggled_v1 -> 89 (1,855); open_v2 -> 11, 82, 83, 86 (54,684). Every set also has `test_episode` rows (episodes of pool tasks).

| model | path to a held-out run | held-out tasks it would evaluate | thresholds it would use | command | status / blocker |
|---|---|---|---|---|---|
| **M2 = so400m GC_mlp64_do0.5_wd0.01_ep20** (spatial_loto/final_m2/m2_selection.json) | `spatial_loto/final_m2.py final` | open 11 (seen twice before, v1/v2), inside 85 (unseen), toggled_on 89 (unseen) + test_episode of each | pooled-OOF thresholds from the pool, refit on the whole pool: open -4.950, inside 0.689, toggled_on -6.521 (+ baselines: elapsed, phase, zero-shot, v2) | `cd model/experiments/spatial_loto && bash final_m2.sh final --i-confirm-m2 --threads 3` | **Ready.** One-shot guard (writes final_m2/STARTED, refuses reruns). Runs through pyrun.sh on CPU (pool refit + scoring; not timed; prefer a CPU Slurm job or a node with time). Selection inputs are sha-pinned; they must not change before running. |
| open_v2 LOTO winner C_mlp256_do0.5_wd0.01_ep20 (strict-verified OPEN, 23/24) | **none** | would be open 11, 82, 83, 86 | would be pooled-OOF from the open_v2 pool | -- | **Blocked by design:** loto_open_v2.py refuses `final`; open_v2 is NOT in M2's candidate union (splib.TAGS = base, so400m; plus v3_joint). open_v2/DESIGN.md said M2 should select across v3_joint, spatial AND open_v2 candidates, and left "whether/how" to the owner. Needs an owner decision + a small wrapper (loto_v3.cmd_final with open_v2 patches). Tasks 82/83/86 are a new scene (memory note) and never seen. |
| v3_joint A_mlp256 | `v3_joint/loto_v3.py final` exists | open 11, inside 85, toggled 89 | pooled-OOF | -- | Superseded: PROTOCOL_V3 addendum merged M1 into M2 (no separate v3_joint held-out run). v3_joint is still a reported baseline inside M2's final (`v2` threshold baseline). |
| fine-tune last4 lr1e-5 ep1 | none | -- | -- | -- | Not prepared: DESIGN forbids held-out use; needs a refit on all 24 tasks + a final script (owner decision, GPU). |

## Things to decide before pressing the button
1. **Which model(s) spend the held-out tasks.** As pinned, M2 = so400m GC (selected with pooled thresholds). The strict reanalysis
   (model/experiments/strict_threshold/RESULTS.md) shows no predicate of it is "visually verified" under strict thresholds; the held-out
   run uses pool-chosen thresholds on unseen tasks, i.e. it IS the strict-type test. That is fine to run; just do not change the selection now.
2. **open_v2:** the strongest result (OPEN strict-verified on 23/24 LOTO tasks) has no held-out path. If the owner wants 82/83/86 evaluated,
   decide it now and add it as a separately reported held-out evaluation of that one model (not re-selected), before seeing any held-out numbers.
3. Report which held-out sets were seen before: open 11 twice (v1, v2); 85, 89, 82, 83, 86 never.
