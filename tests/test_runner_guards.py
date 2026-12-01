import importlib.util
import json
import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402


def _load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(PKG, "scripts", f"{name}.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


run_extension = _load("run_extension")
analyze_extension = _load("analyze_extension")


def test_refuses_without_seal(tmp_path):
    assert run_extension.check_ready(str(tmp_path)) == ["no seal: results/freeze.json missing"]


def test_refuses_when_sealed_file_changed(tmp_path):
    (tmp_path / "PROTOCOL.md").write_text("v1")
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    assert run_extension.check_ready(str(tmp_path)) == []
    (tmp_path / "PROTOCOL.md").write_text("v2")
    assert run_extension.check_ready(str(tmp_path)) == ["changed: PROTOCOL.md"]


def test_refuses_to_reuse_output_dir(tmp_path):
    out = str(tmp_path / "results" / "extension" / "run-1")
    run_extension.make_out_dir(out)
    with pytest.raises(FileExistsError):
        run_extension.make_out_dir(out)


def test_analysis_refuses_to_overwrite(tmp_path):
    path = tmp_path / "analysis.json"
    path.write_text(json.dumps({}))
    with pytest.raises(FileExistsError):
        integrity.open_new(str(path), "x")


def test_mcnemar_exact_values():
    a = np.array([True] * 10 + [False] * 2)
    b = np.array([False] * 10 + [True] * 2)
    r = analyze_extension.mcnemar_exact(a, b)
    assert (r["a_only"], r["b_only"]) == (10, 2)
    assert abs(r["p_two_sided"] - 2 * sum(__import__("math").comb(12, i) for i in range(3)) / 2 ** 12) < 1e-12


def test_cluster_boot_covers_known_difference():
    rng = np.random.default_rng(0)
    labels = np.repeat(np.arange(200), 2)
    a = rng.normal(0.1, 1, 400)
    b = a - 0.1
    ci = analyze_extension.cluster_boot({"a": a, "b": b}, labels, lambda d: d["a"].mean() - d["b"].mean(), n_boot=200)
    assert ci["ci95"][0] <= 0.1 + 1e-9 and ci["ci95"][1] >= 0.1 - 1e-9


def test_verdict_rules():
    v = analyze_extension.verdict
    assert v({"ci95": [0.01, 0.05], "ci90": [0.015, 0.045]}, {"ci95": [-0.01, 0.01], "ci90": [-0.008, 0.008]}, 0.02).startswith("shape explains")
    assert v({"ci95": [-0.01, 0.01], "ci90": [-0.008, 0.008]}, {"ci95": [-0.09, -0.03], "ci90": [-0.08, -0.04]}, 0.02).startswith("search adds")
    assert v({"ci95": [-0.01, 0.01], "ci90": [-0.008, 0.008]}, {"ci95": [-0.03, 0.03], "ci90": [-0.025, 0.025]}, 0.02).startswith("no held-out gain")
    assert v({"ci95": [-0.05, 0.08], "ci90": [-0.04, 0.07]}, {"ci95": [-0.05, 0.05], "ci90": [-0.04, 0.04]}, 0.02) == "inconclusive"
