"""Analysis of a sealed extension run. Usage: python scripts/analyze_extension.py <run_name>

Writes results/extension/<run_name>/analysis.json (refuses to overwrite).
"""
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

N_BOOT, SEED = 10000, 0
MARGIN_LOGP = 0.04        # equivalence margin for mean true-class log-probability (nats)
MARGIN_TOP1 = 0.02        # equivalence margin for top-1 (2 points)
CR_FLOOR = 0.99           # candidate aggregate rate must be at least 0.99 x quality 50's on the cohort
MIN_DISCORDANT = 50


def cluster_boot(values_by_name, labels, stat, n_boot=N_BOOT, seed=SEED):
    """Percentile intervals of stat(resampled arrays) with classes as the resampling unit."""
    classes = np.unique(labels)
    idx_by_class = [np.flatnonzero(labels == c) for c in classes]
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(n_boot):
        pick = np.concatenate([idx_by_class[i] for i in rng.integers(0, len(classes), len(classes))])
        out.append(stat({k: v[pick] for k, v in values_by_name.items()}))
    out = np.array(out)
    return {"ci95": [float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))],
            "ci90": [float(np.percentile(out, 5)), float(np.percentile(out, 95))]}


def mcnemar_exact(correct_a, correct_b):
    b = int(np.sum(correct_a & ~correct_b))
    c = int(np.sum(~correct_a & correct_b))
    n = b + c
    if n == 0:
        return {"a_only": b, "b_only": c, "p_two_sided": 1.0}
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return {"a_only": b, "b_only": c, "p_two_sided": min(1.0, 2 * p)}


def compare(arr, labels, a, b, metric):
    key = (lambda n: f"logp_{n}") if metric == "logp" else (lambda n: f"pred_{n}")
    if metric == "logp":
        va, vb = arr[key(a)].astype(float), arr[key(b)].astype(float)
    else:
        va, vb = (arr[key(a)] == labels).astype(float), (arr[key(b)] == labels).astype(float)
    res = {"diff": float(va.mean() - vb.mean())}
    res.update(cluster_boot({"a": va, "b": vb}, labels, lambda d: d["a"].mean() - d["b"].mean()))
    if metric == "top1":
        res["mcnemar"] = mcnemar_exact(va.astype(bool), vb.astype(bool))
    return res


def verdict(primary, ramp_vs_winner, margin):
    lo, hi = primary["ci95"]
    lo90, hi90 = ramp_vs_winner["ci90"]
    if lo > 0 and -margin < lo90 and hi90 < margin:
        return "shape explains: ramp beats quality 50 and is equivalent to the winner"
    if ramp_vs_winner["ci95"][1] < -margin:
        return "search adds: winner beats ramp by more than the margin"
    p90 = primary["ci90"]
    if -margin < p90[0] and p90[1] < margin:
        return "no held-out gain from shape: ramp equivalent to quality 50"
    return "inconclusive"


def analyze(d):
    arr = dict(np.load(os.path.join(d, "scores.npz")))
    labels = arr["labels"]
    meta = json.load(open(os.path.join(d, "meta.json")))
    q_lo, q_hi = meta["q_bracket"]
    raw = arr["raw_bytes"].sum()
    cr = {k[6:]: float(raw / arr[k].sum()) for k in arr if k.startswith("bytes_")}
    res = {"n": int(len(labels)), "cr_aggregate": cr,
           "cr_check": {n: cr[n] >= CR_FLOOR * cr["q50"] for n in ("ramp", "winner")}}
    res["primary_ramp_vs_q50_logp"] = compare(arr, labels, "ramp", "q50", "logp")
    res["ramp_vs_winner_logp"] = compare(arr, labels, "ramp", "winner", "logp")
    res["winner_vs_q50_logp"] = compare(arr, labels, "winner", "q50", "logp")
    for a, b in (("ramp", "q50"), ("winner", "q50"), ("ramp", "winner")):
        res[f"{a}_vs_{b}_top1"] = compare(arr, labels, a, b, "top1")
    disc = res["ramp_vs_q50_top1"]["mcnemar"]
    res["discordant_pairs_ramp_q50"] = disc["a_only"] + disc["b_only"]
    res["top1_informative"] = res["discordant_pairs_ramp_q50"] >= MIN_DISCORDANT
    # Mechanism check: shuffled ramp against the standard curve interpolated at its rate.
    c_lo, c_hi, c_s = cr[f"q{q_lo}"], cr[f"q{q_hi}"], cr["shuffled_ramp"]
    w = 0.5 if c_lo == c_hi else (c_lo - c_s) / (c_lo - c_hi)
    vals = {"s": (arr["pred_shuffled_ramp"] == labels).astype(float), "lo": (arr[f"pred_q{q_lo}"] == labels).astype(float),
            "hi": (arr[f"pred_q{q_hi}"] == labels).astype(float)}
    stat = lambda v: v["s"].mean() - ((1 - w) * v["lo"].mean() + w * v["hi"].mean())  # noqa: E731
    res["mechanism_shuffled_vs_standard_top1"] = {"diff": float(stat(vals)), "weight_hi": float(w), **cluster_boot(vals, labels, stat)}
    res["verdict_primary"] = verdict(res["primary_ramp_vs_q50_logp"], res["ramp_vs_winner_logp"], MARGIN_LOGP)
    res["verdict_top1"] = verdict(res["ramp_vs_q50_top1"], res["ramp_vs_winner_top1"], MARGIN_TOP1)
    if not all(res["cr_check"].values()):
        res["verdict_primary"] = "failure: compression-rate match broke on the cohort"
    with integrity.open_new(os.path.join(d, "analysis.json"), "x") as f:
        json.dump(res, f, indent=1)
    return res


def main():
    res = analyze(os.path.join(PKG, "results/extension", sys.argv[1]))
    print(json.dumps({k: res[k] for k in ("n", "cr_check", "verdict_primary", "verdict_top1")}, indent=1))


if __name__ == "__main__":
    main()
