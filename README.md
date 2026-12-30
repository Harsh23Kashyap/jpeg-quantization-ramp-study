# Sorted JPEG tables and one fixed ramp

An independent study of one idea in Li, De Sa and Sampson, "Optimizing JPEG Quantization for Classification Networks" (ReCoML 2020, arXiv 2003.02874v1). The authors released no code, so every part of this study is a reimplementation.

## Project links

- [Live study website](https://harsh23kashyap.github.io/jpeg-quantization-ramp-study/)
- [GitHub repository](https://github.com/Harsh23Kashyap/jpeg-quantization-ramp-study)

## Question

The paper finds that random quantization tables, sorted so the step sizes grow along the zig-zag path, beat standard JPEG for ResNet50 at the same compression rate. This study asks whether one fixed table with the average shape of those sorted tables, a straight ramp along the zig-zag path, also beats standard JPEG quality 50 on held-out images. The plan was registered and sealed before the run (PROTOCOL.md, results/freeze.json), with no amendments.

## Finding

- Primary result: on 2,000 held-out ImageNetV2 MatchedFrequency images (2 per class, 1,000 classes), the ramp minus quality 50 in mean true-class log-probability under ResNet50 is -0.0069 nats, 95% interval [-0.0300, 0.0161]. The target, a lower bound above 0, is missed. The 90% interval [-0.0264, 0.0127] lies inside the equivalence margin of plus or minus 0.04 nats, so the registered outcome is "no held-out gain from shape: ramp equivalent to quality 50".
- Control: quality 50 got 1,122 of 2,000 images right (top-1) at compression rate 22.98; the ramp got 1,135 of 2,000 at rate 22.97 (+0.65 points, 95% interval [-0.30, 1.65]). At 2,000 images the smallest top-1 effect detectable with 80% power is 2.17 points, so top-1 cannot resolve a gain the size of the paper's 0.91-point held-out gain.
- Sorted table chosen on 334 development images: 1,117 of 2,000 at rate 23.48, -0.25 points against quality 50 (95% interval [-1.25, 0.75]).
- Mechanism check: the ramp's 64 values in shuffled order got 989 of 2,000 at rate 21.45, 7.38 points below the standard curve at that rate (95% interval [-8.81, -5.92]), as registered.

FINDINGS.md has the full results, and CLAIMS.md and claims.json trace every number to a file.

## What was reproduced, extended and built

- Reproduced: the paper's baseline comparison at small scale. On 100 development images the reimplementation was within tolerance on 4 of 4 conditions stated before the run: 3 of 3 uniform random tables fell below the standard curve, and quality 50 got 63 of 100 right at rate 22.05. The paper's 1 to 2 point gain for sorted tables was not resolved at that size, as stated in advance.
- Extended and measured: the ramp table, a sorted table selected on development images, and the shuffled ramp, each scored on the 2,000 cohort images against standard quality 50, 55 and 60.
- Built: a one-page site (website/) that shows the 6 scored tables as 8 by 8 grids with the zig-zag path, compares any two of them with the registered test where one exists, and exports a comparison record that website/tools/check_export.py checks.

## Install and run

Commands run from this folder. CPU only; tested on macOS on Apple silicon with Python 3.12.

```
cd environment && uv sync --frozen --python 3.12 && cd ..
environment/.venv/bin/python -B -m pytest -q tests
bash scripts/fetch_inputs.sh
```

`scripts/fetch_inputs.sh` downloads the ResNet50 weights and the ImageNetV2 MatchedFrequency archive (about 1.3 GB) at pinned revisions; environment/README.md lists the sha256 of each.

- Extension run (about 55 minutes on a loaded 14-core laptop): `environment/.venv/bin/python -B scripts/run_amended.py run_extension <new-run-name>`, then `environment/.venv/bin/python -B scripts/analyze_extension.py <new-run-name>`
- Separate validator: `environment/.venv/bin/python -B validate/validate_extension.py <run-name> "$(mktemp -d)/validation.json"`
- Rerun comparison: `environment/.venv/bin/python -B validate/compare_rerun.py run-1 <new-run-name> "$(mktemp -d)/rerun.json"`
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview` (preview binds 127.0.0.1)

The inputs go in the folder named by `STUDY_CACHE_ROOT`; unset, that is `../../cache` from this folder (AMENDMENT-1.md). scripts/fetch_inputs.sh, validate/validate_extension.py and the tests read the variable directly. The sealed src/pipeline.py still names the original laptop's folder, so runs after the amendment start through `scripts/run_amended.py`, which points the loaded pipeline at that folder and then runs the unchanged runner (`run_extension` as above, or `run_baseline <new-run-name>`). The runners also import a small helper module (`integrity`, which opens output files that must not exist yet) from a private research toolkit that is not part of this release. src/pipeline.py and the runners are sealed, so editing them breaks the seal check.

## Evidence labels

- actual local execution: the extension run (results/extension/run-1) and the baseline runs
- locally frozen: PROTOCOL.md, the run and analysis scripts, src/, the tests and the environment files, 11 files sealed before the run (results/freeze.json); AMENDMENT-1, written after the run, and the files later runs depend on, 17 files sealed in results/freeze-amendment-1.json
- separately implemented local validation: validate/validate_extension.py, which imports nothing from src/ or scripts/; 78 of 78 checks passed and 10 of 10 planted corruptions were rejected
- clean rerun: results/extension/rerun-1 matched run-1 on 124 compared fields with 0 differences, in the same environment
- locally QA checked: the site, 43 of 43 QA checks passed
- unrun: the full development baseline, a fresh environment build, the Flickr rebuild and an ImageNet validation cross-check

## Limits

- The hosted ImageNetV2 images are already JPEG-compressed; the paper rebuilt MatchedFrequency from the Flickr originals.
- The sorted search here kept 8 candidates from 59 draws and chose on 334 images; the paper drew 4,000 sorted tables on a 2,500-image tuning set. Here 0 of 8 candidates matched quality 50 on the selection images, so the sorted-table gain the ramp was meant to explain did not appear in this setup. Data, encoder (Pillow 12.3.0, 4:2:0 subsampling, one table for luma and chroma), weights and search size all differ, and this run does not separate those causes.
- One network, one set of weights, the quality-50 operating point only.
- The primary endpoint is log-probability; the paper reports top-1.
- The clean rerun used the same environment, so it tests determinism only; a fresh environment build is unrun.

## Licenses and credits

- Code in this repository: MIT License (LICENSE).
- Data, weights and dependencies: DATA_AND_LICENSES.md. No image from the dataset is included here.
- Site tools and the design review method: THIRD_PARTY_NOTICES.md.
- The paper is by Zhijing Li, Christopher De Sa and Adrian Sampson; read at https://arxiv.org/abs/2003.02874v1 and not redistributed here.

Built by Harsh Kashyap.

An independent study of "Optimizing JPEG Quantization for Classification Networks"; not affiliated with or endorsed by its authors.
