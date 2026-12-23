# Auditing the experiment

Use a read-only copy of the evidence. Keep all review notes outside any sealed folder. Commands below start at the extracted OW_ESS_V9_1 root unless stated otherwise.

## Authenticate the input

- In PowerShell use `Get-FileHash -Algorithm SHA256 .\exports\<archive>.zip`. Compare the full digest to the accompanying .sha256 from the sender. Extract the whole archive into a fresh directory. Inspect the manifest before trusting executable code. A checksum verifies consistency with the digest received. It cannot identify a sender.
- For a local result use `python -I -B run.py verify <run_id>`. For a transferred result enter its 22_CHECKSUMS directory and run `python -I -B verify_tree.py`. That verifier checks every listed byte and the member set, then loads the matching source snapshot. The external ZIP digest, the manifest itself and the virtual environment are outside the result manifest.
- The inner core manifest covers tasks, binary tables, legacy measurements, run metadata and the legacy summary. A committed task contains task, body, seconds and sha256 of the compact key-sorted UTF-8 JSON without sha256. events.jsonl records commit digests. The run ID, seed, protocol digest and source digest must match.
- A technical pass is compatible with any scientific decision. Review 21_FINAL_REPORTS/RUN_STATUS.json and 20_AUDIT/review_flags.json separately.

## V9 verification

See docs/dictionary.md. Use the V9 JSON record for the primary decision. The decision field inherited from V8 describes the replication only. Verify replays raw committed summaries, all survivor profiles, pooled witnesses, binary tables and table reductions. It does not independently regenerate every discarded graph, subset or nanosecond reading. Use a separate fresh run for a full numerical replication.

## Replication map

| Work | Raw input and unit | Reduction and failure rule |
|---|---|---|
| E01–E03 | protocol.json, screen.csv, immutable reference definitions | Check disjoint cohorts, integer populations and control fixtures. Reject duplicate IDs, incompatible versions and infeasible allocation. |
| E04–E05 | tasks/eN_K*.json, binary/N_K_F.bin | Rebuild the groups, residual languages, exact energy and binary language, then reconcile disjoint U histograms. Incomplete rows have no paired gap. Check counts by (W,S) in joint.csv and the all-minimizer intersections in ties.csv. |
| E06–E08 | tasks/eta_N_R_D.json and dp_N_R_D.json | Recompute cut masks, weight minima, witness profiles and explicit dynamic program languages. Keep OPEN, DISAGREEMENT and partial bounds distinct. Follow 12_COUNTEREXAMPLES/replay.json in lexicographic parameter order. Minimality is limited to the registered grid. |
| E09–E11 | legacy/raw, legacy/checkpoints, constructions.csv, coverage.csv and eN_K_timing.json | Match jobs and pairs. Exclude warm-ups. Retain scores, nanoseconds, high-water bytes and serialized bytes separately. Zero reference qualities do not enter ratios. Reject changed blocks. |
| E12–E14 | energy, fixed-witness controls, timing trials, legacy ablations | Check permutation effects without reoptimization. Inspect paired medians, signs, median absolute deviation, within-session bootstrap endpoints and the unpaired denominator. Preserve all non-passes. |
| E15–E16 | core.json, source, reports and claim ledger | Recompute principal reductions, compare measured environments, inspect each caption and adjudicate claims. Require the researcher and independent review before journal use. |

Within 01_RAW_DATA, inspect tasks/eta_N_R_D.json, find the entry by mask under body.cases and follow its local witness ID to body.witnesses. The bit for cut j is 2^(j-1). To replay a disagreement independently, enumerate smaller admissible instances and compare actual nonempty suffix sets at each cut. For complete instances exhaustive primary counting and a bounded independent lower check are distinct evidence. A node limit is reported in 02_VALIDATION/certificates.csv. Replaying committed counts does not rerun all subset searches.

Inspect 07_STATISTICS/paired.csv for exact rational differences and 14_PERFORMANCE/storage_change.csv for percentages using the G byte denominator. The high-water mark can include earlier work. Full batch wall time covers one build plus both loops. Compare timings only on compatible grids and quote CPU and power state if known.

## Optional history and reproduction

With access to the exact external history files, run `python -I -B audit/history.py "path/to/FULL(6).zip" "path/to/FULL(7).zip"`. This prints historical checks only. It checks archive digests and manifests, shared DP entries, the energy grid, threshold labels and legacy comparison reductions. The historical files are unnecessary for a fresh run.

Use `python -I -B run.py rebuild <original_work_id>` to render another revision from a sealed core. For a second measurement run the clean starter independently, then use `python -I -B run.py compare "path/to/first/result" "path/to/second/result"`. Inputs must have matching source, mode and protocol. Read the comparison folder in exports. The operator must confirm physically independent computers. Never pool SMOKE and FULL, infer a general theorem from finite data, or treat a coverage difference as a win.
