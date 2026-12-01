# FEASIBILITY

Checked 2026-12-01 on the Apple M4 Pro laptop (14 cores, 48 GB), CPU only.

## Tools

| Tool | Version | How installed |
|---|---|---|
| CPython | 3.12.13 (uv-managed) | `uv lock --python 3.12`, then `uv sync --frozen --python 3.12` in `environment/` |
| uv | 0.11.31 | Homebrew, already present |
| torch | 2.15.0 (macOS arm64 wheel) | from `environment/uv.lock` |
| torchvision | 0.29.2 | from `environment/uv.lock` |
| pillow | 12.3.0 | from `environment/uv.lock` |
| numpy, scipy, safetensors, pytest | 2.5.5, 1.18.1, 0.8.0, 9.2.0 | from `environment/uv.lock` |

Lockfile: `environment/uv.lock` (41 packages). No compile-from-source step, no Docker, no network access during runs.

## Pinned inputs

| Input | Revision | sha256 | Where |
|---|---|---|---|
| ResNet50 weights, original torchvision ImageNet weights, safetensors (timm/resnet50.tv_in1k, BSD 3-Clause) | 78f3ecfdb38e06d9b8397f662e7ab8fee96026fa | 5d061a3c593d795bfe682d9b152bafbcf550579873492def3515b46db1189888 | `cache/models/timm-resnet50.tv_in1k/` |
| ImageNetV2 MatchedFrequency (vaishaal/ImageNetV2, MIT tag), 10,000 JPEGs in 1,000 class folders | d626240be2538720e83103a0e1178d24aca8b12c | archive f0c37fdf925916b19ea1323cd9a2208cdb6959ba2c32eef2a7fc393835c9ca7c | `cache/datasets/imagenetv2-matched-frequency/` |

`scripts/fetch_inputs.sh` fetched both (exit 0); the archive downloaded at about 4.9 MB/s. Disk: about 1.2 GB of JPEGs and 102 MB of weights in the shared cache; the package itself holds only code, logs and small result files.

## Preflight

- Pillow writes custom tables exactly: the DQT segment read back equals the table passed in, a single table is used by all three components, subsampling is 4:2:0, and `quality=q` produces the IJG tables scaled by libjpeg's formula (checked at quality 10, 25, 50, 75, 90). Evidence: actual local execution.
- `tests/`: 17 passed (`environment/.venv/bin/python -m pytest -q tests`), including a smoke run of the selection phase on 3 development images and of the analysis on synthetic scores.
- Throughput: 10.2 s median per setting on 100 images (encode, decode and ResNet50 at 224 px, 10 torch threads) with the machine's load average at 42 to 87 from other jobs. The first attempt ran at 52.8 to 76.7 s per setting on 334 images under heavier load. Encode-only rate checks are much cheaper: 24 settings on 100 images finished in a few seconds.
- Quality 50 on our 256 px images gives an aggregate compression rate of 22.05 on 100 development images, close to the paper's "approximately 22".

## Limits found

- The hosted images are already JPEG-compressed; the paper's Flickr rebuild was not attempted (availability unchecked, unrun).
- At about 10 images per second, a 30-minute budget allows roughly 18,000 image-settings. That fixes the evaluation cohort at 2,000 images with 6 settings plus the selection phase (PROTOCOL.md, Costs).
