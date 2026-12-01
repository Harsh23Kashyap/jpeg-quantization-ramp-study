# validate

Written from PROTOCOL.md and the raw run outputs, without importing `src/` or `scripts/`.

- `validate_extension.py <run> [<output.json>]`: recomputes the registered statistics from `scores.npz`, checks cohort membership, rate match, tables and verdicts, and plants 10 corruptions that it must reject. Without an output path it writes `results/extension-<run>-validation.json`.
- `compare_rerun.py <reference> <rerun> [<output.json>]`: compares two runs under the PROTOCOL.md rerun tolerance. Without an output path it writes `results/rerun.json`, and it refuses to compare a run with itself into that file.

Both need the environment in `environment/.venv`. `validate_extension.py` also reads the dataset under `STUDY_CACHE_ROOT`, or `../../cache` from the package folder when it is unset; it restates that rule rather than importing `src/cache_root.py`.
