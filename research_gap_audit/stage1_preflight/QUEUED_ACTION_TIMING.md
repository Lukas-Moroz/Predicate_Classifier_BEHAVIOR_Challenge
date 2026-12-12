# Queued-action timing

The shipped server routes the fresh phase prompt on every control request. It steps the planner before processing the first two warm-up requests, and those requests emit hold actions. After warm-up, the receding-horizon path pops an existing queue before running new inference. Inference takes at most the first 32 actions and applies time warp 2, producing at most 16 executed actions per inference. It executes the first immediately and preserves the other actions when the client prompt changes.

For boundary tick **b**, the first new-phase executed action is the first tick **a ≥ b** whose action originated from an inference consuming that new prompt. Measure **a − b** from the joined server and simulator trace. Under the shipped one-request-per-step path, the queue-derived bound is **0–15 ticks** (0–0.5 s at 30 Hz), assuming actions continue to execute normally. A shorter chunk can reduce the lag. The current environment has no measured task-67 value.

| Source-derived example with full chunks | Command boundary | First new-phase action | Delay |
|---|---:|---:|---:|
| A, phase 18 timer | 890 | 899 | 9 ticks |
| A, phase 19 timer | 1375 | 1379 | 4 ticks |
| C, false at both timers, first forced handoff | 1089 | 1091 | 2 ticks |
| C, false at both timers, second forced handoff | 1742 | 1747 | 5 ticks |

These are arithmetic examples from inference ticks `3 + 16k`, not measured timings. The single hold window is measured in client requests starting at the nominal false decision and ending at the forced command change. A previously queued action can still execute after that change. Keep the queue intact across all arms. Log the nominal boundary, command change, inference tick and first applied action separately. The verifier rejects mismatched client/server ticks, missing prompts, missing action origins and incomplete observed holds. [Live trace verifier](verify_live_trace.py)
