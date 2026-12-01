# tests

23 tests:

- `test_jpegq.py` (8): zig-zag order and round trip, quality scaling, sorted and ramp tables, Pillow writing the custom table, the compression rate definition.
- `test_runner_guards.py` (7): the runner refuses to start without a seal, after a sealed file changed, or into an existing output folder; the analysis refuses to overwrite; McNemar values, the class bootstrap and the verdict rules.
- `test_smoke.py` (2): selection on 3 development images and the analysis on synthetic scores.
- `test_cache_root.py` (6, AMENDMENT-1): `STUDY_CACHE_ROOT` moves every input path, the default is `../../cache` from the package folder, a pipeline with a different layout is refused, the sealed pipeline follows the root, and the launcher refuses other scripts and a missing or broken amendment seal.

`conftest.py` (AMENDMENT-1) points the sealed pipeline at `STUDY_CACHE_ROOT` before the tests import it.

```
PYTHONPATH=../../toolkit environment/.venv/bin/python -B -m pytest -q tests
```

Run from the package folder. Expected: 23 passed. Without the weights and dataset under `STUDY_CACHE_ROOT` (or `../../cache` when it is unset), `test_selection_runs_on_three_dev_images` skips itself (22 passed, 1 skipped). The first three files are sealed in results/freeze.json; all five are in results/freeze-amendment-1.json.
