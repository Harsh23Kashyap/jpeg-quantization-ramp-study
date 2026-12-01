# Data and licenses

Nothing below is redistributed in this repository except our own code, results and site. Downloads go to a shared cache outside the package (scripts/fetch_inputs.sh).

## Our work

- Code (src/, scripts/, tests/, validate/, website/ source and build scripts): MIT License, see LICENSE.
- Results (results/), claims (CLAIMS.md, claims.json) and the written study files: produced by this study and released under the same MIT License.

## Paper

- Li, De Sa, Sampson, "Optimizing JPEG Quantization for Classification Networks", ReCoML 2020, https://arxiv.org/abs/2003.02874v1
- License: arXiv non-exclusive distribution license 1.0. The PDF is not included; read it at the arXiv link.

## Dataset

- ImageNetV2 MatchedFrequency, 10,000 JPEGs, from the Hugging Face copy https://huggingface.co/datasets/vaishaal/ImageNetV2 at revision d626240be2538720e83103a0e1178d24aca8b12c; archive `imagenetv2-matched-frequency.tar.gz`, sha256 f0c37fdf925916b19ea1323cd9a2208cdb6959ba2c32eef2a7fc393835c9ca7c.
- The Hugging Face copy carries an MIT license tag. The ImageNetV2 code (https://github.com/modestyachts/ImageNetV2, HEAD 0b0c3fe89058e4c7ee2348938b3f4f706a931bf3) is under the MIT License (LICENSE read). Its README describes the images as collected from Flickr.
- No image is included here. Rights in individual images were not checked.

## Model weights

- ResNet50 with the original torchvision ImageNet weights, as safetensors: https://huggingface.co/timm/resnet50.tv_in1k at revision 78f3ecfdb38e06d9b8397f662e7ab8fee96026fa, `model.safetensors` sha256 5d061a3c593d795bfe682d9b152bafbcf550579873492def3515b46db1189888.
- License: BSD 3-Clause, per the model card. The weights are not included here.

## Python dependencies (environment/uv.lock pins all 41 packages)

| Package | Version | License (from the installed wheel's metadata) |
|---|---|---|
| numpy | 2.5.5 | BSD-3-Clause AND 0BSD AND MIT AND Zlib AND CC0-1.0 |
| scipy | 1.18.1 | BSD-style license, LICENSE.txt (Enthought, Inc. and SciPy Developers) |
| pillow | 12.3.0 | MIT-CMU |
| torch | 2.15.0 | Apache-2.0 AND Apache-2.0 WITH LLVM-exception AND BSD-2-Clause AND BSD-3-Clause AND BSL-1.0 AND ISC AND MIT AND Zlib |
| torchvision | 0.29.2 | BSD (LICENSE file, BSD 3-Clause) |
| safetensors | 0.8.0 | Apache License 2.0 |
| pytest | 9.2.0 | MIT |

None of these is copied into the repository; they are installed from the lock file.

## Site build tools

Vite 7.3.8 (MIT) and TypeScript 5.9.3 (Apache 2.0); see THIRD_PARTY_NOTICES.md.

## Standards

The standard JPEG luminance and chrominance tables are from ITU-T Recommendation T.81 (1992), Annex K. The quality scaling follows the formula in IJG libjpeg (jcparam.c), written fresh; no IJG source is copied.
