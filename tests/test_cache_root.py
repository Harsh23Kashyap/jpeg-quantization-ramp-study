import importlib.util
import os
import subprocess
import sys
import types

import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
from src import cache_root, pipeline  # noqa: E402


def _sealed_layout(root):
    data = os.path.join(root, cache_root.DATA_REL)

    def split(data_dir=data):
        return data_dir
    return types.SimpleNamespace(ROOT=root, DATA_DIR=data, WEIGHTS=os.path.join(root, cache_root.WEIGHTS_REL), split=split)


def _launcher():
    spec = importlib.util.spec_from_file_location("run_amended", os.path.join(PKG, "scripts", "run_amended.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_variable_moves_every_path(tmp_path):
    mod = _sealed_layout("/elsewhere/cache")
    assert cache_root.apply(mod, {cache_root.ENV: str(tmp_path)}) == str(tmp_path)
    assert mod.ROOT == str(tmp_path)
    assert mod.DATA_DIR == os.path.join(str(tmp_path), cache_root.DATA_REL)
    assert mod.WEIGHTS == os.path.join(str(tmp_path), cache_root.WEIGHTS_REL)
    assert mod.split() == mod.DATA_DIR


def test_default_is_two_levels_above_the_package():
    assert cache_root.root({}) == os.path.normpath(os.path.join(PKG, "..", "..", "cache"))


def test_refuses_a_different_layout():
    mod = _sealed_layout("/elsewhere/cache")
    mod.DATA_DIR = "/elsewhere/cache/other"
    with pytest.raises(RuntimeError):
        cache_root.apply(mod, {})


def test_sealed_pipeline_follows_the_root():
    # conftest.py applied the amendment before any test module imported the sealed pipeline
    assert pipeline.ROOT == cache_root.root()
    assert pipeline.split.__defaults__ == (pipeline.DATA_DIR,) == (cache_root.path(cache_root.DATA_REL),)
    assert pipeline.WEIGHTS == cache_root.path(cache_root.WEIGHTS_REL)


def test_launcher_refuses_other_scripts():
    proc = subprocess.run([sys.executable, "-B", os.path.join(PKG, "scripts", "run_amended.py"), "power_check"],
                          capture_output=True, text=True, timeout=60)
    assert proc.returncode != 0 and "usage" in proc.stderr


def test_launcher_refuses_without_or_with_broken_amendment_seal(tmp_path):
    from prt import integrity
    launcher = _launcher()
    assert launcher.check_ready(str(tmp_path)) == [f"no amendment seal: {launcher.SEAL} missing"]
    (tmp_path / "AMENDMENT-1.md").write_text("v1")
    integrity.seal(str(tmp_path), ["AMENDMENT-1.md"], out=launcher.SEAL, label="amendment-1")
    assert launcher.check_ready(str(tmp_path)) == []
    (tmp_path / "AMENDMENT-1.md").write_text("v2")
    assert launcher.check_ready(str(tmp_path)) == ["changed: AMENDMENT-1.md"]
