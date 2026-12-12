# Stage 1 v2 hold duration

One additional budget for a held phase equals **one full median phase duration**. The shipped OCI source layer contains both `scripts/subtask_transitions.json` and `scripts/b1k/build_phase_plans.py`. The builder copies `dur_q[label][9]` as q50 and rounds to two decimals in the shipped display plan. Raw task-67 priors preserve the 30 Hz frame resolution.

| Phase | Raw q50 seconds | Plan display | One hold in simulator ticks |
|---|---:|---:|---:|
| 18, open refrigerator | 23.033333333333335 | 23.03 | **691** |
| 19, place tupperware inside | 10.566666666666666 | 10.57 | **317** |

Multiplying each raw value by 30 gives an integer to numeric precision. Recover those integers once. Applying a ceiling to the display value 10.57 would add a spurious tick. The numbers corroborate the reported approximate 23 s and 10.6 s as shipped median priors. The available builder and prior do not verify the subset of attempts with successful physical outcomes. Confirm actual transitions and the successful-duration medians with live successful-demo shadow evidence before calibration. Keep the configured windows frozen if the evidence matches. A material discrepancy returns the protocol for review.

A retains its nominal 890/485-tick deadlines. C and D use the same 691/317-tick extensions. The common phase ceilings are 1,581/802/531 ticks, with a shared outer limit of **2,914 ticks** (about 97.13 s, two warm-up ticks included). If the nominal check happens at tick n, requests n through n+W−1 retain the old prompt. The controller issues the next prompt at n+W, independent of predicate state. Action timing can lag the prompt change through the unchanged server queue.

[Frozen configuration](protocol_v2.json) · [Revised protocol](../STAGE1_REFRAME.md)
