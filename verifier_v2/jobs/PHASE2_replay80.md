# Development replay proof · task 80
- **What** — Stage raw episode 00800010 and its pinned media, validate the recording and assets, replay with contacts, and build INSIDE crops plus a contact sheet.
- **Why** — The raw episode already passed the CPU preflight for three broken-glass/bin pairs. This run tests actual playback and aligned label and crop generation on the development set.
- **Estimate** — 0.5–1.5 GPU job-hours and 0.25–2 CPU job-hours. The replay has a four-hour wall limit.
- **Dependencies** — The staging node needs the existing Hugging Face token and pinned demo access. Each job uses `afterok`. GPU playback and crop generation are unverified.

Allocation 15725404 staged RGB, depth and metadata. It failed because the state extractor expected string arguments. The wrapper now passes strings. A local run reused the downloads, extracted 8,579 pose rows and passed the exact asset and three-pair preflight. From the KOA login node, run `bash verifier_v2/jobs/PHASE2_replay80.sh --retry`. The launcher checks accounting for the failed first allocation and uses a distinct retry ledger. Live replay and crop outputs remain unverified.
