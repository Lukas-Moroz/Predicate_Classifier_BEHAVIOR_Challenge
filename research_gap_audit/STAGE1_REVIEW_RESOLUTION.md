# Stage 1 independent review resolution

**NO-GO for calibration and paired execution.** Review v2 is implemented and frozen as the mechanics and eligibility configuration. No real task-67 snapshot, verified successful-demo trace, or live shipped-follower trace was available. Pair assignments and calibrated probabilities have therefore not been frozen with study data. Neither calibration nor paired execution began.

| Review blocker | Resolution | Evidence status |
|---|---|---|
| B1, sham | C–D estimates the value of physical-state information beyond phase-specific hold frequency. D receives plan phase only. Calibration supplies one frozen probability and one seeded offset per phase. | Phase-only allocation tested offline. Counts remain unknown pending authorized calibration. |
| B2, outcome isolation | Measure phase 18's downstream placement at phase 19's first nominal boundary before its gate. Measure phase-19 recovery during the hold and short-chain success with retained released placement. | Controller logs the pre-gate result, recovery and expiry separately. Live outcome traces remain unavailable. |
| B3, hold duration | Use full median-prior windows of 691 and 317 ticks. A retains the shipped timer and stopped rule. C/D share the windows and all arms share common caps. | Shipped raw prior and exact tick derivation verified. Successful-outcome interpretation remains a live gate. |

## Remaining launch gates

- **Action and RNG parity.** The shipped session server initializes JAX RNG to `seed + session_id`. A websocket reset invokes wrapper reset and does not recreate the session RNG. Fresh-process session 0 on the same seed is mandatory. Pre-intervention observation signatures and 23-D executed actions must agree exactly on the matched A/C run. If live restores introduce observation drift, use identical recorded inputs to diagnose follower determinism and resolve environment drift before claiming parity. The shared follower route and queue stay intact. No live parity trace exists.
- **Predicates and aperture.** Static task binding, USD articulation, and shipped Open implementation were inspected. A live successful demo must show false→true OPEN and released INSIDE, and true→false OPEN at closing. The checker records the live joint positions, thresholds and actual OPEN witness. Static asset metadata cannot establish which joint was above threshold at an actual restored frame.
- **Restoration and clocks.** Require exact writer/runtime build identity and two equivalent real restores with no fabricated grasp. A mid-attempt state begins a fresh approved phase-18 attempt at tick 1 with empty planner and server queues, restored physical state and two counted warm-up requests. Exclude if fresh clock/session state or the required tupperware attachment cannot be proved.
- **Unknowns and feasibility.** Zero unknowns at real restore/shadow qualification. More than 10% unknown at reached nominal phase checks or insufficient projected holds makes the comparison infeasible. Per phase require at least four projected holds among the 32 paired C trials and at least two distinct calibration starts with a hold. These design thresholds are prospective pilot choices, not measured operating characteristics or a power claim.

## Authorization and dependencies

1. Arrange an authenticated read-only export of one approved phase-start snapshot, one approved failed-open snapshot, exact writer/build and asset provenance, and the relevant successful task-67 demonstrations or physics-stepped shadow captures. The unauthenticated GCS reads still fail.
2. Provide access to a compatible GPU host for a small real restore/shadow and follower parity preflight using the pinned shipped image. This turn made no scheduler submission.
3. If outcome-verified successful durations disagree with the shipped priors, review the discrepancy before revising the frozen config. Authorize calibration only after the real preflight gates clear. Authorize the paired pilot separately after calibration feasibility and the probability freeze pass.

[Updated reframe](STAGE1_REFRAME.md) · [Updated execution checklist](STAGE1_EXECUTION_CHECKLIST.md) · [Frozen configuration](stage1_preflight/protocol_v2.json) · [Sham specification](stage1_preflight/SHAM_RANDOMIZATION_SPEC.md) · [Outcome specification](stage1_preflight/OUTCOME_MEASUREMENT_SPEC.md) · [Hold derivation](stage1_preflight/HOLD_DURATION_DERIVATION.md) · [Validation report](stage1_preflight/STAGE1_VALIDATION_REPORT_V2.md)
