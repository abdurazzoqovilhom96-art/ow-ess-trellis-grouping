# Continuation checklist

This starter has no run and no results. Follow 00_READ_FIRST.md. Keep communication with the researcher in Uzbek and all technical artifacts in English. Only the researcher initiates FULL. Do not mix run IDs or import earlier measurements.

For a continuation stop the writer first, use 08_EXPORT_HANDOFF.bat, then 09_VERIFY_HANDOFF.bat. Preserve both the ZIP and its checksum. The transfer excludes Python, wheels, the virtual environment and completed reports. Keep the original starter too. An extracted transfer must pass 09_VERIFY_HANDOFF.bat before any changes. Read HANDOFF/CURRENT.json, HANDOFF/NEXT.md, the work folder's continuation.json and events.jsonl when present. If the host or Python differs, keep unfinished timing series separate. Start a fresh run for independent hardware evidence.

Use 03_RESUME.bat on the original host after a stop. A transferred sealed core can regenerate a report. A completed result needs 04_VERIFY.bat. If the report is sealed but export was interrupted, use 06_EXPORT_RESULTS.bat. Never infer a journal decision or an expert endorsement from checksums. The optional INPUTS.csv inventory concerns historic references only. Prior archives are unnecessary for ordinary operation.
