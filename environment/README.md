# Environment

CPU only, macOS on Apple silicon (tested on an Apple M4 Pro, 48 GB). No GPU, no Docker, no credentials.

## Python

```
cd environment
uv sync --frozen --python 3.12
.venv/bin/python -m pytest -q ../tests
```

`uv.lock` pins every package. The direct pins are numpy 2.5.5, scipy 1.18.1, pillow 12.3.0, torch 2.15.0, torchvision 0.29.2, safetensors 0.8.0 and pytest 9.2.0, on CPython 3.12.13.

## Inputs

`scripts/fetch_inputs.sh` downloads both inputs into the folder named by `STUDY_CACHE_ROOT`, or into the shared cache `../../cache` relative to the package when it is unset (AMENDMENT-1):

| Input | Source | Revision | sha256 |
|---|---|---|---|
| ResNet50 weights (original torchvision ImageNet weights, safetensors) | https://huggingface.co/timm/resnet50.tv_in1k | 78f3ecfdb38e06d9b8397f662e7ab8fee96026fa | `model.safetensors` 5d061a3c593d795bfe682d9b152bafbcf550579873492def3515b46db1189888 |
| ImageNetV2 MatchedFrequency, 10,000 JPEGs | https://huggingface.co/datasets/vaishaal/ImageNetV2 | d626240be2538720e83103a0e1178d24aca8b12c | archive `imagenetv2-matched-frequency.tar.gz` f0c37fdf925916b19ea1323cd9a2208cdb6959ba2c32eef2a7fc393835c9ca7c |

The archive is streamed and only the extracted JPEGs are kept (about 1.2 GB). `src/pipeline.py` checks the weights' sha256 before loading. Licenses: weights BSD 3-Clause (model card), ImageNetV2 code MIT, Pillow MIT-CMU, torchvision BSD 3-Clause.

## Commands

On the original laptop, the runs before AMENDMENT-1 went through the toolkit's one-job-at-a-time lock:

```
cd <workspace>/toolkit
python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_baseline.py <run_name> --plan small --every 10 --sorted 6 --uniform 3
```

On any other machine, start a run through `scripts/run_amended.py`, which reads the inputs from `STUDY_CACHE_ROOT` or `../../cache`. Calling `scripts/run_baseline.py` or `scripts/run_extension.py` directly reads the fixed laptop path on line 14 of the sealed `src/pipeline.py`. From the package folder:

```
PYTHONPATH=../../toolkit environment/.venv/bin/python -B scripts/run_amended.py run_baseline <run_name> --plan small --every 10 --sorted 6 --uniform 3
```
