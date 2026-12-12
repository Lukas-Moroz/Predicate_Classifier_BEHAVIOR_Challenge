# Feasibility: unary object-state predicates from raw HDF5 state (written 2026-11-30)

Scripts: `state_data.py` (decoder), `probe_states.py`, `probe_task70.py`, `check_alignment.py`, `led_lag.py`.
Logs/results: `toggle_verified.jsonl`, `thermal_verified.jsonl`, `alignment_v2.jsonl`, `led_lag.jsonl`.
(Codex did the decoder, probes and `build/`; Claude did the QC, LED-lag measurement, finalize, reports.)

## Verified (read from the recordings)
- `ToggledOn` is serialized for the target object in all 4 candidate tasks (0 radio, 70 microwave, 77 modem, 89 fax),
  as 2 floats `[value, hand_in_marker_steps]` (matches `omnigibson/object_states/toggle.py` dump/load, lines ~247-258).
  24 episodes (6/task): exactly one 0→1 transition per episode (phase annotation at the flip: "press" / "turn on
  switch"). **It never turns back off**, so "on" ≡ "after the press".
- `Temperature` (1 float) and `MaxTemperature` are serialized for thermal objects. Task 70: microwave Temperature is
  constant 23 °C in recordings (the microwave does not heat), but food objects change: chicken_breast_81 starts at
  −29 to −38 °C and ends at 28–48 °C; bread_slice_80 −26…−29 → 23 °C; plates −2 → 17–48 °C.
  So **`frozen` (Temperature ≤ 0, `frozen.py`) is label-feasible in task 70** (crossing events exist);
  `cooked` (MaxTemperature ≥ cook temperature, `cooked.py`) is NOT in task 70 (chicken max 28–48 °C). Task 45/95 show
  hotdog/baking-sheet temps up to 65–91 °C (1 episode each downloaded; cooked not built).
- Carry-forward is needed (state dump holds awake objects only): decoder carries the last explicit value only through
  rows where the object entry is absent; ambiguous/rejected hits are counted, `ambiguous_rows` = 0 everywhere.
  Explicit-row coverage is 33–99 % per episode; remaining rows are carried values, never guessed.
- Frame↔row offset: ego-motion cross-correlation peaks at f−2 for tasks 70/77/89 and f−1 for task 0 (curves are broad,
  r≈.66–.77; `alignment_v2.jsonl`). Rows within ±2 of a flip are flagged `near_toggle_transition`; `offset_ambiguous`
  where neighbouring rows disagree. Task 0 was recorded with OmniGibson 3.7.0-alpha (others 3.8.0), so its offset may differ.
- All 24 episodes decoded and labelled; no `-1` labels; splits identical to `data/` and `data_relational/` for the 6
  overlapping task-70 episodes (0 mismatches).

## Visual finding (verified on all 24 episodes, `led_lag.jsonl`, `contact_sheet_toggle_events.png`)
The toggle indicator LED turns red→green. The green LED becomes visible in the crop **2–35 raw rows (median ≈ 7) after
the simulator bit flips** (the hand/finger often covers it right after the press, so this is not pure render lag).
154 label-1 rows precede the first visible green and carry flag `led_not_yet_visible`; they keep the simulator label
(user decision: keep hard examples). Expect an irreducible error band right after each press.

## Assumed / not verified
- Frozen/cooked visual cues (`get_texture_change_params`: frozen whitens albedo +0.3) not checked in the video; frozen
  may be nearly invisible → likely a label that images cannot support. Not built.
- Whether the challenge's online evaluation uses the same bit. Per-task BDDL goals were not re-read here
  (see `../../bddl_predicate_coverage`: toggled_on 7 tasks, cooked 6, frozen 2).
