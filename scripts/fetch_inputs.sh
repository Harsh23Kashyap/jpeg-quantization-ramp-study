#!/bin/bash
# The archive is streamed: sha256 taken on the fly, only the extracted JPEGs kept.
set -euo pipefail
# AMENDMENT-1: the cache root is $STUDY_CACHE_ROOT, or the cache folder two levels above the package folder.
PKG="$(cd "$(dirname "$0")/.." && pwd)"
C="${STUDY_CACHE_ROOT:-$PKG/../../cache}"
M="$C/models/timm-resnet50.tv_in1k"
D="$C/datasets/imagenetv2-matched-frequency"
mkdir -p "$M" "$D"
MREV=78f3ecfdb38e06d9b8397f662e7ab8fee96026fa
DREV=d626240be2538720e83103a0e1178d24aca8b12c
if [ ! -f "$M/model.safetensors.sha256" ]; then
  curl -sSL -o "$M/model.safetensors" "https://huggingface.co/timm/resnet50.tv_in1k/resolve/$MREV/model.safetensors"
  curl -sSL -o "$M/README.md" "https://huggingface.co/timm/resnet50.tv_in1k/resolve/$MREV/README.md"
  shasum -a 256 "$M/model.safetensors" > "$M/model.safetensors.sha256"
fi
if [ ! -f "$D/DOWNLOAD_DONE" ]; then
  curl -sSL "https://huggingface.co/datasets/vaishaal/ImageNetV2/resolve/$DREV/imagenetv2-matched-frequency.tar.gz" \
    | tee >(shasum -a 256 > "$D/archive.sha256") | tar xzf - -C "$D"
  sleep 2
  date -u +%Y-%m-%dT%H:%M:%SZ > "$D/DOWNLOAD_DONE"
fi
