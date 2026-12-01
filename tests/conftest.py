"""AMENDMENT-1: the sealed tests read the inputs from STUDY_CACHE_ROOT (src/cache_root.py)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src import cache_root, pipeline  # noqa: E402

cache_root.apply(pipeline)
