# OW-ESS V9.1: boundary selection and deterministic trellis width

Replication package: code, frozen protocol, proofs and audit tools for the study
of whether keeping whole groups at a fixed energy boundary can require more
deterministic trellis states than free selection.

**Paper:** *Cost of grouping boundary words in weight-two shaping trellises*
(manuscript under preparation; not yet peer reviewed).

> **Status:** working draft. External review, second-machine replication and
> priority review are **pending**. Results hold only on the tested grid and do
> not estimate a population frequency.

## Layout
| Path | Content |
|---|---|
| `run.py` | Entry point (`start`, `resume`, `verify`, `test`, ...) |
| `src/` | Implementation and reference code |
| `tests/` | Offline unit tests (36 tests) |
| `results/FULL_20261221_050708_ef04f5/` | Sealed result tree as individual files (paper tables and figures, raw data, proofs, audit, checksums) |
| `data/` | Archived raw tables (`data/v9`) and validation summary |
| `scripts/` | Independent re-check of the manuscript numbers |
| `protocol/` | Frozen design and protocol |
| `docs/` | Claims, proofs, prior-art records, issue register |
| `audit/` | Checksum verification and replay tools |
| `HANDOFF/` | Continuation inputs |
| `*.bat` | Windows launchers (see `00_READ_FIRST.md`) |


## Main results (budget two)
| Result | Value |
|---|---|
| Ordered graphs with peak width 2, lengths 3 to 17 | 1,730 graphs, 27,131,992 extensions tested, 0 discrepancies |
| Grouping raises the optimal peak width from 2 to 3 | Characterized by five quadratic families (Theorem 3) |
| Power-of-two code sizes up to length 65,536 | 511 strict gains among 890,363 eligible cases |
| Exact minimum grouped state sum over all reading orders | Closed form (Theorem 5), checked on 364 cells with n = 3..14 |
| Balanced products, r = 10 (n = 2,046) | Excess of 601 states over free selection |
| Measured product codes (n = 10..66) | Excess of 3 states / 96 bytes; no consistent speed difference |

## Re-check the numbers (no ZIP needed)
`data/v9/` holds the raw CSV tables of run `FULL_20261221_050708_ef04f5`.
The script uses the standard library only.

```powershell
python -I -B scripts/verify_manuscript.py
python -I -B scripts/verify_manuscript.py --brute   # adds exhaustive reading-order search, n <= 9
```

## Requirements
CPython 3.11 to 3.13 (64-bit). Pinned packages are in `requirements.lock`.
`wheel_manifest.json` lists the Windows wheels used by the original package;
they are not stored in this repository.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.lock
```

## Check the code
```powershell
.\.venv\Scripts\python.exe -I -B -X utf8 run.py test
```

## Reproduce
The FULL run writes data locally and takes a long time. See
`00_READ_FIRST.md` and `protocol/PROTOCOL.md`. The sealed result of run
`FULL_20261221_050708_ef04f5` (ZIP, SHA-256
`c3741049908b3f5f1d5d7335ca5d0a8b7567e50b0ede88e7a2aeb0cdf02ec9d3`) is
distributed separately (Release). Verify it before extraction, then use
`04_VERIFY.bat` / `audit/verify_tree.py`.

## Reviewer notes
- Each manuscript table value traces to raw data through `claim_ledger.csv`
  in the sealed result (`20_AUDIT/`).
- Proofs: `docs/proofs.md`, `docs/graph_proofs.md`. Prior art: `docs/prior_art.md`.
- Limitations and open cases: `docs/review.md`, `docs/ISSUE_REGISTER.csv`.

## License
Released under the MIT License, see `LICENSE`. This includes the reference code
adapted from OW-ESS V7.1.

`docs/NOTICES.md` and its copy in the sealed result predate this license and say
that no public license is granted. They are kept unchanged because their SHA-256
digests are recorded; the `LICENSE` file supersedes that statement.
