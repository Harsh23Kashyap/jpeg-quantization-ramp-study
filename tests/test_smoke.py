"""End-to-end smoke tests on development images and synthetic scores; no evaluation-cohort image is opened."""
import importlib.util
import json
import os
import sys
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
from src import jpegq, pipeline  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(PKG, "scripts", f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


have_inputs = os.path.exists(pipeline.WEIGHTS) and os.path.isdir(pipeline.DATA_DIR)


@pytest.mark.skipif(not have_inputs, reason="pinned inputs not in the cache")
def test_selection_runs_on_three_dev_images(monkeypatch):
    rx = _load("run_extension")
    monkeypatch.setattr(rx, "N_CANDIDATES", 1)
    monkeypatch.setattr(rx, "CR_BAND", 3.0)
    dev = pipeline.split()["dev"][:3]
    imgs = [pipeline.prepare(p) for p, _, _ in dev]
    labels = np.array([d[1] for d in dev])
    with ThreadPoolExecutor(4) as pool:
        sel = rx.select(pipeline.load_model(), imgs, imgs, labels, pool, jpegq, pipeline)
    assert sel["winner"] is not None and len(sel["shuffled_ramp"]) == 64
    assert sorted(sel["shuffled_ramp"]) == sorted(sel["ramp"]["table"])
    json.dumps(sel)


def test_analysis_runs_on_synthetic_scores(tmp_path):
    ax = _load("analyze_extension")
    rng = np.random.default_rng(0)
    n = 400
    labels = np.repeat(np.arange(200), 2)
    arrays = {"labels": labels, "raw_bytes": np.full(n, 1000)}
    for name, nbytes in (("q50", 45), ("ramp", 44), ("winner", 44), ("shuffled_ramp", 30), ("q25", 31), ("q30", 29)):
        arrays[f"pred_{name}"] = np.where(rng.random(n) < 0.6, labels, -1)
        arrays[f"logp_{name}"] = rng.normal(-1, 0.5, n).astype(np.float32)
        arrays[f"bytes_{name}"] = np.full(n, nbytes)
    np.savez_compressed(tmp_path / "scores.npz", **arrays)
    (tmp_path / "meta.json").write_text(json.dumps({"q_bracket": [25, 30]}))
    monkeypatch_boot = ax.N_BOOT
    try:
        ax.N_BOOT = 100
        res = ax.analyze(str(tmp_path))
    finally:
        ax.N_BOOT = monkeypatch_boot
    assert res["cr_check"] == {"ramp": True, "winner": True}
    assert res["verdict_primary"] in ("shape explains: ramp beats quality 50 and is equivalent to the winner",
                                      "search adds: winner beats ramp by more than the margin",
                                      "no held-out gain from shape: ramp equivalent to quality 50", "inconclusive")
    with pytest.raises(FileExistsError):
        ax.analyze(str(tmp_path))
