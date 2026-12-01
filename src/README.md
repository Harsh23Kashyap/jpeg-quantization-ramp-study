# src

The table and model code used by every run. Sealed before the extension run (results/freeze.json).

- `jpegq.py`: the standard tables (ITU-T T.81 Annex K), zig-zag conversion, IJG quality scaling, sorted random, uniform random and ramp tables, encoding with a custom table through Pillow, reading the written tables back, and the compression rate.
- `pipeline.py`: the ImageNetV2 split into development and cohort images, ResNet50 loading with a sha256 check on the weights, and scoring.

- `cache_root.py` (AMENDMENT-1, sealed in results/freeze-amendment-1.json): the input folder is `STUDY_CACHE_ROOT`, or `../../cache` from the package folder when it is unset. `apply()` points the loaded `pipeline` module there; `pipeline.py` itself still holds the original laptop's absolute path and is not edited.

Tests: `PYTHONPATH=../../toolkit environment/.venv/bin/python -B -m pytest -q tests` from the package folder.
