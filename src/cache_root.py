"""Input cache root for AMENDMENT-1: read from STUDY_CACHE_ROOT instead of the fixed path in the sealed pipeline.py.

Unset, the root is the cache folder two levels above the package folder: beside projects/ on the original laptop
(the same folder the sealed ROOT names) and beside packages/ in the batch ZIP.
"""
import os

ENV = "STUDY_CACHE_ROOT"
PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_REL = "datasets/imagenetv2-matched-frequency/imagenetv2-matched-frequency-format-val"
WEIGHTS_REL = "models/timm-resnet50.tv_in1k/model.safetensors"


def root(environ=None):
    value = (os.environ if environ is None else environ).get(ENV)
    return os.path.abspath(value) if value else os.path.normpath(os.path.join(PKG, "..", "..", "cache"))


def path(rel, environ=None):
    return os.path.join(root(environ), rel)


def apply(pipeline, environ=None):
    """Point the sealed pipeline module at root(). The file stays unchanged; only the loaded module's paths move."""
    if (os.path.relpath(pipeline.DATA_DIR, pipeline.ROOT) != DATA_REL or os.path.relpath(pipeline.WEIGHTS, pipeline.ROOT) != WEIGHTS_REL
            or pipeline.split.__defaults__ != (pipeline.DATA_DIR,)):
        raise RuntimeError("src/pipeline.py does not have the layout AMENDMENT-1 expects (ROOT, DATA_DIR, WEIGHTS, split default)")
    r = root(environ)
    pipeline.ROOT = r
    pipeline.DATA_DIR = os.path.join(r, DATA_REL)
    pipeline.WEIGHTS = os.path.join(r, WEIGHTS_REL)
    pipeline.split.__defaults__ = (pipeline.DATA_DIR,)
    return r
