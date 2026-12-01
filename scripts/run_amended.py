"""AMENDMENT-1 launcher: run a sealed runner with the inputs read from STUDY_CACHE_ROOT (src/cache_root.py).

Usage: python -B scripts/run_amended.py {run_baseline|run_extension} <runner arguments>
Refuses to start if results/freeze-amendment-1.json is missing or broken; run_extension.py then checks
results/freeze.json itself. Needs PYTHONPATH=../../toolkit for the prt helper.
"""
import os
import runpy
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNNERS = ("run_baseline", "run_extension")
SEAL = "results/freeze-amendment-1.json"


def check_ready(pkg=PKG):
    if not os.path.exists(os.path.join(pkg, SEAL)):
        return [f"no amendment seal: {SEAL} missing"]
    try:
        from prt import integrity
    except ImportError:
        return ["prt helper not importable: set PYTHONPATH=../../toolkit"]
    return integrity.check_seal(pkg, SEAL)


def main(argv):
    if not argv or argv[0] not in RUNNERS:
        sys.exit(f"usage: run_amended.py {{{'|'.join(RUNNERS)}}} <runner arguments>")
    problems = check_ready()
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    sys.path.insert(0, PKG)
    from src import cache_root, pipeline
    root = cache_root.apply(pipeline)
    if not (os.path.isdir(pipeline.DATA_DIR) and os.path.isfile(pipeline.WEIGHTS)):
        sys.exit(f"inputs not found under {root}: run scripts/fetch_inputs.sh with the same {cache_root.ENV}")
    source = f"from {cache_root.ENV}" if os.environ.get(cache_root.ENV) else "default"
    print(f"cache root {root} ({source})", file=sys.stderr, flush=True)
    script = os.path.join(PKG, "scripts", argv[0] + ".py")
    sys.argv = [script, *argv[1:]]
    runpy.run_path(script, run_name="__main__")


if __name__ == "__main__":
    main(sys.argv[1:])
