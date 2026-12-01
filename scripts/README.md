# scripts

Run from the package folder with the environment in `environment/.venv`.

- `fetch_inputs.sh`: downloads the weights and the ImageNetV2 MatchedFrequency archive at pinned revisions into `STUDY_CACHE_ROOT`, or `../../cache` when it is unset (run with `bash`).
- `run_amended.py {run_extension|run_baseline} <args>` (AMENDMENT-1): checks results/freeze-amendment-1.json, points the pipeline at `STUDY_CACHE_ROOT` and runs the named runner unchanged. Use it for every run after the amendment; it needs `PYTHONPATH=../../toolkit`.
- `run_baseline.py <run_name>`: development-slice baseline (standard qualities, sorted, uniform and ramp tables).
- `power_check.py`: baseline verdict checks and the detectable-effect calculation from a baseline run.
- `run_extension.py <run_name>`: the sealed extension run; writes `results/extension/<run_name>/` and refuses to overwrite it.
- `analyze_extension.py <run_name>`: the registered analysis; writes `analysis.json` beside the run.

`run_extension.py` and `analyze_extension.py` are sealed (results/freeze.json); `run_amended.py`, `run_baseline.py` and both of them are also in the AMENDMENT-1 seal.
