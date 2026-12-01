"""Compare a clean rerun directory with run-1 by the PROTOCOL.md rerun tolerance and write results/rerun.json.

Usage: python -B validate/compare_rerun.py run-1 rerun-1 [output path]
Tolerance (PROTOCOL.md, Rerun tolerance): identical selection tables and aggregate rates;
per-setting top-1 within 0.001 and mean log-probability within 0.001 nats.
Added here, stricter than the protocol: the cohort file list and labels must be identical.
Per-image bytes, predictions and log-probabilities, the receipt and analysis.json are reported but do not decide the match.
"""
import gzip
import json
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = {"top1": 0.001, "logp_mean": 0.001, "top1_sel": 0.001, "logp_sel": 0.001}
EXACT = ["table", "cr_aggregate", "cr_dev", "cr50_dev", "quality", "n", "s", "e", "draws", "n_dev_all", "n_dev_sel",
         "meta (n_cohort, cr_shuffled_cohort, q_bracket, std_cr_cohort)", "scores.npz files", "scores.npz labels"]
EXCLUDED = ["seconds", "total_seconds", "acc50_sel and logp50_sel use the top1_sel and logp_sel tolerances",
            "progress.jsonl (timings only)"]
SEALED = ["PROTOCOL.md", "scripts/run_extension.py", "src/pipeline.py", "src/jpegq.py", "environment/uv.lock"]
ENV = ("same locked environment: environment/.venv, built earlier from environment/uv.lock and not rebuilt; "
       "runner and analysis started as python -B with PYTHONDONTWRITEBYTECODE=1, PYTHONNOUSERSITE=1 and "
       "PYTHONPYCACHEPREFIX=/nonexistent-pycache-prefix (a directory that does not exist), so no stored bytecode was read "
       "and none was written; environment variables whose names match TOKEN, SECRET, KEY, PASS, CRED, AUTH, AWS_ or SSH_ "
       "were removed; the runner keeps no on-disk cache (cohort and development images are decoded from the cached "
       "dataset files in memory on every run); same laptop as run-1")
TOOLKIT = "../../toolkit"
CLEAN = ("env = {k: v for k, v in os.environ.items() if not re.search('TOKEN|SECRET|KEY|PASS|CRED|AUTH|^AWS_|^SSH_', k.upper())}; "
         "env.update(PYTHONDONTWRITEBYTECODE='1', PYTHONNOUSERSITE='1', PYTHONPYCACHEPREFIX='/nonexistent-pycache-prefix'); ")
COMMANDS = {
    "rerun-1": [
        f"cd {PKG} && set -o noclobber && {{ echo \"started $(date +%Y-%m-%dT%H:%M:%S%z)\"; cd {TOOLKIT} && python3 -B -m prt heavy -- "
        f"python3 -B -c \"import os, re, sys; sys.path.insert(0, '{TOOLKIT}'); from prt import integrity; P = '{PKG}'; {CLEAN}"
        "print('slot acquired', __import__('time').strftime('%Y-%m-%dT%H:%M:%S%z'), flush=True); "
        "r = integrity.run_with_receipt([P + '/environment/.venv/bin/python', '-B', P + '/scripts/run_extension.py', 'rerun-1'], "
        "P + '/results/receipts/extension-rerun-1.json.gz', cwd=P, timeout=5400, env=env, inputs=[P + '/PROTOCOL.md', "
        "P + '/scripts/run_extension.py', P + '/src/pipeline.py', P + '/src/jpegq.py', P + '/environment/uv.lock']); "
        "print(r['returncode'], r['seconds']); sys.exit(r['returncode'] if r['returncode'] is not None else 124)\"; "
        f"echo \"exit $?\"; echo \"finished $(date +%Y-%m-%dT%H:%M:%S%z)\"; }} > {PKG}/results/rerun-1.outer.log 2>&1",
        f"cd {TOOLKIT} && python3 -B -c \"import os, re, sys; sys.path.insert(0, '{TOOLKIT}'); "
        f"from prt import integrity; P = '{PKG}'; {CLEAN}"
        "r = integrity.run_with_receipt([P + '/environment/.venv/bin/python', '-B', P + '/scripts/analyze_extension.py', 'rerun-1'], "
        "P + '/results/receipts/analysis-rerun-1.json.gz', cwd=P, timeout=1800, env=env, inputs=[P + '/scripts/analyze_extension.py', "
        "P + '/results/extension/rerun-1/scores.npz', P + '/results/extension/rerun-1/meta.json']); "
        "print(r['returncode'], r['seconds']); sys.exit(r['returncode'] if r['returncode'] is not None else 124)\"",
        f"cd {PKG} && PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/nonexistent-pycache-prefix "
        "environment/.venv/bin/python -B validate/validate_extension.py rerun-1",
        f"cd {PKG} && PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX=/nonexistent-pycache-prefix "
        "environment/.venv/bin/python -B validate/compare_rerun.py run-1 rerun-1",
    ],
}


def load(run):
    d = os.path.join(PKG, "results/extension", run)
    with open(os.path.join(d, "selection.json")) as f:
        sel = json.load(f)
    with open(os.path.join(d, "meta.json")) as f:
        meta = json.load(f)
    with open(os.path.join(d, "settings.jsonl")) as f:
        settings = {r["name"]: r for r in map(json.loads, filter(str.strip, f))}
    with open(os.path.join(d, "analysis.json")) as f:
        analysis = json.load(f)
    with np.load(os.path.join(d, "scores.npz")) as z:
        arrays = {k: z[k] for k in z.files}
    return {"selection": sel, "meta": meta, "settings": settings, "analysis": analysis, "arrays": arrays}


def walk(a, b, path, diffs, compared):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in ("seconds", "total_seconds"):
                continue
            if k not in a or k not in b:
                diffs.append({"field": f"{path}.{k}", "reference": a.get(k), "rerun": b.get(k), "rule": "present in both"})
                continue
            walk(a[k], b[k], f"{path}.{k}", diffs, compared)
        return
    if isinstance(a, list) and isinstance(b, list) and a and isinstance(a[0], dict):
        if len(a) != len(b):
            diffs.append({"field": path, "reference": len(a), "rerun": len(b), "rule": "same length"})
            return
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", diffs, compared)
        return
    compared.append(path)
    key = path.rsplit(".", 1)[-1].split("[")[0]
    key = {"acc50_sel": "top1_sel", "logp50_sel": "logp_sel"}.get(key, key)
    if key in TOL and isinstance(a, (int, float)) and isinstance(b, (int, float)):
        if abs(a - b) > TOL[key]:
            diffs.append({"field": path, "reference": a, "rerun": b, "rule": f"within {TOL[key]}"})
    elif a != b:
        diffs.append({"field": path, "reference": a, "rerun": b, "rule": "exact"})


def cohort(A, B, diffs, compared):
    for k in ("files", "labels"):
        compared.append(f"scores.npz.{k}")
        a, b = A["arrays"][k], B["arrays"][k]
        if a.shape != b.shape or not np.array_equal(a, b):
            n = int((a != b).sum()) if a.shape == b.shape else None
            diffs.append({"field": f"scores.npz.{k}", "reference": f"{len(a)} entries", "rerun": f"{len(b)} entries, {n} differ",
                          "rule": "exact"})


def per_image(A, B):
    a, b = A["arrays"], B["arrays"]
    if a["labels"].shape != b["labels"].shape:
        return {"comparable": False}
    out = {"raw_bytes_equal": bool(np.array_equal(a["raw_bytes"], b["raw_bytes"])), "settings": {}}
    for name in A["settings"]:
        out["settings"][name] = {
            "bytes_equal": bool(np.array_equal(a[f"bytes_{name}"], b[f"bytes_{name}"])),
            "prediction_disagreements": int((a[f"pred_{name}"] != b[f"pred_{name}"]).sum()),
            "logp_max_abs_diff": float(np.abs(a[f"logp_{name}"].astype(float) - b[f"logp_{name}"].astype(float)).max()),
            "n": int(len(a[f"pred_{name}"])),
        }
    return out


def analysis_summary(A, B):
    keys = ("verdict_primary", "verdict_top1", "cr_check", "top1_informative", "discordant_pairs_ramp_q50")
    out = {k: {"reference": A["analysis"].get(k), "rerun": B["analysis"].get(k)} for k in keys}
    for k in ("primary_ramp_vs_q50_logp", "ramp_vs_q50_top1", "ramp_vs_winner_logp", "mechanism_shuffled_vs_standard_top1"):
        out[k] = {r: {f: X["analysis"][k][f] for f in ("diff", "ci95")} for r, X in (("reference", A), ("rerun", B))}
    out["verdicts_equal"] = all(out[k]["reference"] == out[k]["rerun"] for k in ("verdict_primary", "verdict_top1"))
    return out


def receipt(new):
    path = os.path.join(PKG, "results/receipts", f"extension-{new}.json.gz")
    if not os.path.exists(path):
        return {"path": None}
    with gzip.open(path) as f:
        r = json.load(f)
    with open(os.path.join(PKG, "results/freeze.json")) as f:
        seal = json.load(f)["files"]
    hashes = {os.path.relpath(p, PKG): h for p, h in r["input_sha256"].items()}
    return {"path": os.path.relpath(path, PKG), "cmd": r["cmd"], "returncode": r["returncode"], "timed_out": r["timed_out"],
            "seconds": r["seconds"], "inputs_equal_seal": sum(hashes.get(p) == seal.get(p) for p in SEALED), "inputs_sealed": len(SEALED)}


def main():
    ref, new = sys.argv[1], sys.argv[2]
    dest = sys.argv[3] if len(sys.argv) > 3 else os.path.join(PKG, "results", "rerun.json")
    if ref == new and len(sys.argv) <= 3:
        sys.exit("refusing to write results/rerun.json from a run compared with itself")
    A, B = load(ref), load(new)
    diffs, compared = [], []
    for part in ("selection", "meta", "settings"):
        walk(A[part], B[part], part, diffs, compared)
    cohort(A, B, diffs, compared)
    out = {
        "label": "clean rerun",
        # ENV describes rerun-1 on the original laptop; a later rerun records its environment in its receipt
        "environment": ENV if new == "rerun-1" else f"not recorded here: see results/receipts/extension-{new}.json.gz and CODEX_RETURN.json",
        "reference_run": f"results/extension/{ref}",
        "rerun": f"results/extension/{new}",
        "commands": COMMANDS.get(new, [f"not recorded in validate/compare_rerun.py; see results/receipts/extension-{new}.json.gz"]),
        "receipt": receipt(new),
        "compared": compared,
        "excluded_fields": EXCLUDED,
        "tolerances": {"exact": EXACT, **TOL},
        "matched": not diffs,
        "differences": diffs,
        "per_image": per_image(A, B),
        "analysis": analysis_summary(A, B),
    }
    with open(dest, "x") as f:
        json.dump(out, f, indent=1)
    print(f"matched={out['matched']} compared {len(compared)} fields, {len(diffs)} differences, "
          f"verdicts_equal={out['analysis']['verdicts_equal']} -> {dest}")


if __name__ == "__main__":
    main()
