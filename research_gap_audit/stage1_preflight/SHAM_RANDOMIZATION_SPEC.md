# Stage 1 v2 phase-only sham

**Estimand.** The C–D contrast estimates the value of physical-state information beyond phase-specific hold frequency under the common timing, follower and matched-start protocol.

Run calibration only after the critical gates clear and authorization is recorded. Calibration has eight fixed starts with two repeat seeds. For each phase j, use the C records and freeze pⱼ = Fⱼ/Nⱼ, where Nⱼ counts reached first nominal boundaries and Fⱼ counts their false predicate readings. Unknown readings enter Nⱼ and do not increment Fⱼ. No phase reached means no opportunity. Preserve input SHA, counts, shadow provenance, protocol and draw seed.

D accepts only the plan phase. For the nth D opportunity in that phase, compare floor(n pⱼ + uⱼ) with floor((n−1) pⱼ + uⱼ), holding when the first is larger. Draw one independent offset per phase deterministically from the frozen seed, store its 64-bit numerator and evaluate the comparison with rational arithmetic. Pairing fixes the execution order. D logs the phase counter, probability and decision without access to start type, reason, elapsed time, predicate truth or a paired C outcome. Preserve counters across trials in the frozen order.

Estimate expected paired C holds per phase as **32 × (Nⱼ/16) × pⱼ = 2Fⱼ**. A phase needs at least four projected holds and holds on at least two distinct calibration snapshots. This is a pilot feasibility floor. The current expected counts are unavailable because calibration has not run. Stop before pairing if a phase has no opportunities, unknowns exceed 10% of reached first nominal checks, or either exposure floor fails. Report the realized C and D counts and phase timing without adapting allocation.

[Freeze implementation](freeze_design.py) · [Frozen design constants](protocol_v2.json)
