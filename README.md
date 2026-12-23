# OW-ESS V9.1: boundary selection and deterministic trellis width

Replication package: code, frozen protocol, proofs and audit tools for the study
of whether keeping whole groups at a fixed energy boundary can require more
deterministic trellis states than free selection.

> **Status:** working draft. External review, second-machine replication and
> priority review are **pending**. Results hold only on the tested grid and do
> not estimate a population frequency.

## Layout
| Path | Content |
|---|---|
| `run.py` | Entry point (`start`, `resume`, `verify`, `test`, ...) |
| `src/` | Implementation and reference code |
| `tests/` | Offline unit tests (36 tests) |
| `protocol/` | Frozen design and protocol |
| `docs/` | Claims, proofs, prior-art records, issue register |
| `audit/` | Checksum verification and replay tools |
| `HANDOFF/` | Continuation inputs |
| `*.bat` | Windows launchers (see `00_READ_FIRST.md`) |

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

## License and rights
No license is granted yet. See `docs/NOTICES.md`: the legacy code is adapted
from OW-ESS V7.1 and redistribution rights are for the rights holders to
confirm. Add a `LICENSE` file only after that decision.
