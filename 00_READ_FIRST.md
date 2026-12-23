# OW-ESS 9.1 • Starting a fresh experiment

**Keep the original ZIP and record its SHA-256 digest.** The experimental data will be generated locally. Only the researcher starts FULL. Review the decision rule in [DESIGN.md](protocol/DESIGN.md) and the [frozen protocol](protocol/PROTOCOL.md) before launch. Neither a positive outcome nor journal acceptance is guaranteed.

## Start on Windows

1. Install ordinary 64-bit CPython 3.13 with the Python launcher, venv and pip if absent. The interpreter is separate. On Windows x64 this package contains the 13 locked wheels for standard CPython 3.13. Python 3.12 or 3.11 can use pip with internet access. Use a local disk. Keep 4 GiB free as a working allowance and more for repeated runs. The entry guard requires 1 GiB of disk space and over 400 MiB available memory when observable. It cannot predict all peak requirements.
2. Extract **all** to a new, short, writable location. For example, extract to `D:\` to create `D:\OW_ESS_V9_1`. Keep every earlier release and its results separate. Enter the folder containing the BAT files. Avoid synchronized folders. No administrator rights, GPU, compiler or TeX installation are required for the standard review copy.
3. Connect power and close other workloads. Leave sleep disabled during measurement if possible. Run this in PowerShell or double-click the file in Explorer.

```powershell
.\02_START.bat
```

Preflight checks source digests, capacity guards, declared packages, local wheel hashes and write access. Setup uses a local `.venv`. The program checks installed versions before using this environment. One foreground run writes new data. Do not open a second writer. The first energy shard with a measured duration supplies a **per-case** time estimate. It excludes later certificate, timing, analysis and export phases. A whole-run duration has not been measured.

## Controls

| File | Action |
|---|---|
| 01_PREFLIGHT.bat | Check the project and machine before measurement. |
| 02_START.bat | Start a new FULL ID. If unfinished work exists, use Resume. Use once per independent run. |
| 03_RESUME.bat | Resume the latest unfinished FULL after its process stops. If only its export is missing, recheck the sealed result and finish the export without new timings. |
| 04_VERIFY.bat | Recompute key reductions. Require a matching sealed directory, ZIP and SHA-256 file. |
| 05_OPEN_RESULTS.bat | Open the selected V9 HTML report in the default Windows application. |
| 06_EXPORT_RESULTS.bat | Verify and export. Recheck an existing identical archive. |
| 07_SMOKE_TEST.bat | Exercise the pipeline on four historical/control cases. The outcome is TEST_ONLY. |
| 08_EXPORT_HANDOFF.bat | At an idle checkpoint create a portable continuation in exports. |
| 09_VERIFY_HANDOFF.bat | Check a transfer before resuming or the latest local transfer archive. |
| 10_REBUILD_REPORT.bat | Use the sealed core to build a separate revision without repeating measurements. |
| 11_RUN_TESTS.bat | Run offline software tests. No FULL outcomes are generated. |
| 12_OPEN_EXPORTS.bat | Open the export folder in Explorer. |

Commands that select an ID prefer FULL, then the newest matching directory. For a specific run append its exact directory name, for example `.\04_VERIFY.bat FULL_YYYYMMDD_HHMMSS_xxxxxx` with the actual ID. Resume and rebuild take the original work ID. If multiple runs exist, verify the displayed ID. For the same CLI on Linux use `python3 -I -B -u -X utf8 run.py preflight` then `smoke` or the authorized `start`. Install venv support and allow pip access to the pinned wheels.

## What to inspect and return

| Path relative to this directory | Contents |
|---|---|
| `work/<id>/` | Checkpoints, state, logs, raw records, core seal. Keep for recovery. |
| `results/<id>/00_PAPER/` | Main V9 report in PDF, HTML and Markdown. Figures in PNG, PDF and SVG. Tables in PNG, PDF, CSV, XLSX and LaTeX. Editable manuscript.tex. |
| `results/<id>/01_RAW_DATA/v9/` | Graphs, raw reductions, witnesses, trials and matched comparisons. |
| `results/<id>/02_VALIDATION/V9.json` | Primary finite decision, test limits and discrepancy log. |
| `results/<id>/21_FINAL_REPORTS/REPORT.html` | Replication appendix. Keep the sibling directories together. |
| `results/<id>/21_FINAL_REPORTS/RUN_STATUS.json` | Technical state, scientific decision and publication state. |
| `results/<id>/08_TABLES/` and `09_FIGURES/` | V8 replay assets. Long tables use numbered PNG pages. |
| `results/<id>/17_MANUSCRIPT/` | Draft in Markdown and TeX, portable review_copy.pdf with rendering dependencies. Optional manuscript.pdf requires working pdflatex. |
| `results/<id>/20_AUDIT/` | Asset checks, claim ledger and pending editorial decisions. |
| `exports/FULL_<id suffix>.zip` and matching `.sha256` | Send these two files for independent review after verification. |

The final folder is created only after validation. After a successful run, 05_OPEN_RESULTS.bat opens the main report and 12_OPEN_EXPORTS.bat opens the ZIP folder. If export was interrupted after sealing, use 03_RESUME.bat or 06_EXPORT_RESULTS.bat. Neither command overwrites conflicting evidence. For an older job, specify its ID. Do not edit the contents. SMOKE archives are excluded from scientific interpretation. A working draft still needs author sign-off, visual inspection, independent mathematics and source review. Read [the claim register](docs/claims.md) and [journal checks](docs/journal.md).

## Recovery and troubleshooting

- If PowerShell cannot find the launcher, use `Get-ChildItem -Filter *.bat` in the extracted folder. Use the leading `.\`. To open the results manually use `explorer.exe ".\results"`.
- A missing finished FULL output means the program has no sealed result to open yet. Check `work/<id>/state.json`. If stopped, use Resume. The final step can also be retried after a rendering error. Keep all files together.
- A live lock prevents simultaneous writers. Windows and Linux release the lock when its owner exits. Leave the file alone. Keep diagnostic files from work. Source or checkpoint changes abort reuse. Restore a matching verified backup or start a separate run in a clean extraction.
- On a missing renderer, preserve the computation. Restore the verified wheel directory or pip access. Use Start if no run was created or Resume if a run is incomplete. Check `20_AUDIT/review_flags.json` for the actual formats. Set `$env:OW8_TIFF="1"` before running to request extra TIFFs. Work outside the sealed results if preparing a publication.
- Keep the same computer, interpreter and project for a timed run. After moving a project do not copy the virtual environment. A second computer needs a fresh run to support a replication claim.
- See [audit instructions](audit/REPLAY.md), [technical issues](docs/ISSUE_REGISTER.csv), [software notices](docs/NOTICES.md) and [transfer notes](HANDOFF/START_HERE.md).
