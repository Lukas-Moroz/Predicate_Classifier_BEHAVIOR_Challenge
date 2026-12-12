# Brief G: References

## Goal
A clean, verified `refs.bib`: every cited key exists, every entry is correct, and nothing is cited from memory alone.

## Rubric requirement
"References." The sample reports use numbered references with full bibliographic details.

## Read first
`03_paper_skeleton/refs.bib` and all `sections/*.tex` (run `grep -o '\\cite[pt]\?{[^}]*}'` to list the cited keys).

## Tasks
1. **Verify every entry:** authors, title, venue, year, and DOI or arXiv ID. Priority: the three marked `VERIFY`
   (π0.5 `intelligence2025pi05`, RoboMonkey `kwok2025robomonkey`, Agia et al. `agia2024unpacking`).
2. **Add the missing entries:**
   - openpi-comet: the `pi05-b1kpt50-cs32` checkpoint repo or report used in the BEHAVIOR challenge, as `@misc`
     with URL and access date;
   - OmniGibson, if it is cited separately from BEHAVIOR-1K;
   - the BEHAVIOR challenge 2025, if referenced.
3. **Merge new entries** from agents B, C, F and H. Remove duplicates and use consistent key style
   (`firstauthorYEARword`).
4. **Find dangling keys.** Check that every `\cite` key resolves and that no bib entry is left unused, unless it is
   intentionally kept.
5. **Use preprints only when needed.** Prefer the published version, and cite arXiv only when there is no venue.

## Pitfalls
- Do not invent DOIs. If you cannot find one, use the arXiv ID or URL and flag it in the hand-back note.
- Author lists for large-lab papers (Physical Intelligence, Google) are long. Copy them from the arXiv page; do not
  shorten them by hand unless you use "and others" consistently.

## Deliverable
- The updated `refs.bib`.
- `G_handback.md` with a table: key | verified (y/n) | source URL | notes.
