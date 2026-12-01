# AMENDMENT-1: input cache root from an environment variable

Written 2026-12-01, after run-1, rerun-1 and the audit, before any further run. Sealed into `results/freeze-amendment-1.json` under the label `amendment-1`. The protocol seal `results/freeze.json` (label `protocol`, 11 files) is not replaced and its files are not edited.

## Why

The sealed `src/pipeline.py` names this laptop's cache folder as an absolute path on line 14 (`ROOT`). `DATA_DIR`, `WEIGHTS` and the default argument of `split()` are built from it. On any other machine the runners cannot find the inputs, so 5 Codex steps work only on this laptop: fetch the inputs, check the archive hash, the fresh-environment rerun, the validation of that rerun and the full development baseline. The final verifier found this (VERIFICATION.md, Codex handoff).

## What changes

- New `src/cache_root.py`. The cache root is the value of `STUDY_CACHE_ROOT` when it is set. Unset, it is the `cache` folder two levels above the package folder: beside `projects/` on this laptop, where it is the folder the sealed `ROOT` names, and beside `packages/` in the batch ZIP. `apply()` moves `ROOT`, `DATA_DIR`, `WEIGHTS` and the `split()` default of the loaded pipeline module to the same relative locations under that root. It refuses if the sealed module does not have that layout.
- New `scripts/run_amended.py`. It checks this amendment's seal, applies the root, stops if the weights or the image folder are missing there, prints the root to stderr and then runs the unchanged `scripts/run_extension.py` or `scripts/run_baseline.py` with their own arguments. `run_extension.py` still checks `results/freeze.json` before it starts.
- New `tests/conftest.py`, which applies the root before the sealed tests import the pipeline, and new `tests/test_cache_root.py` with 6 tests.
- Outside both seals: `scripts/fetch_inputs.sh` and `validate/validate_extension.py` read the same variable with the same default.

## What does not change

- No sealed file is edited. PROTOCOL.md, `src/pipeline.py`, `src/jpegq.py`, the runner, the analysis script, the tests and the environment files keep the hashes recorded in `results/freeze.json`.
- Data, cohort rule, methods, control, primary endpoint, analysis plan, seeds and rerun tolerance stay as registered in PROTOCOL.md.
- run-1 and rerun-1 ran before this amendment with the sealed path; their outputs are not touched.
- The sealed `load_model()` still checks the weights against the pinned sha256. The dataset archive hash is still checked by the Codex step and by the validator.
- The runner stores cohort file names relative to `DATA_DIR`, so a run under another root can be compared with run-1 field by field.

## Applies to

Every run started after this amendment, through `scripts/run_amended.py`: `fresh-1` (fresh-environment rerun) and `dev-03` (full development baseline), both unrun. Each writes a new run directory and refuses an existing one.

## Seal

```
python3 -m prt seal <package> AMENDMENT-1.md PROTOCOL.md environment/pyproject.toml environment/uv.lock scripts/analyze_extension.py scripts/run_amended.py scripts/run_baseline.py scripts/run_extension.py src/__init__.py src/cache_root.py src/jpegq.py src/pipeline.py tests/conftest.py tests/test_cache_root.py tests/test_jpegq.py tests/test_runner_guards.py tests/test_smoke.py --out results/freeze-amendment-1.json --label amendment-1
python3 -m prt check-seal <package> --seal results/freeze-amendment-1.json
```
