"""Baseline verdict checks and the discriminating-power calculation, from a development-slice baseline run.

Usage: python scripts/power_check.py <baseline_run_name>   (writes results/baseline/<run>/checks.json, refuses to overwrite)
"""
import json
import os
import sys

import numpy as np
from scipy.stats import spearmanr

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

Z = 1.959964 + 0.841621   # two-sided alpha 0.05, power 0.8


def interp_standard(std, cr):
    """Standard top-1 linearly interpolated at a compression rate (std: list of (cr, top1))."""
    pts = sorted(std)
    xs, ys = [p[0] for p in pts], [p[1] for p in pts]
    return float(np.interp(cr, xs, ys))


def main():
    d = os.path.join(PKG, "results/baseline", sys.argv[1])
    rows = [json.loads(line) for line in open(os.path.join(d, "settings.jsonl"))]
    z = np.load(os.path.join(d, "preds.npz"))
    labels, preds, lp = z["labels"], z["preds"], z["logp_true"]
    std = [(r["cr_aggregate"], r["top1"]) for r in rows if r["kind"] == "standard"]
    q50 = next(r for r in rows if r.get("quality") == 50)
    i50 = q50["index"]
    out = {"n_images": int(len(labels)), "q50_top1": q50["top1"], "q50_cr": q50["cr_aggregate"]}
    out["uniform_below_curve"] = [{"cr": r["cr_aggregate"], "top1": r["top1"], "std_at_cr": interp_standard(std, r["cr_aggregate"]),
                                   "below": r["top1"] < interp_standard(std, r["cr_aggregate"])} for r in rows if r["kind"] == "uniform"]
    near = [r for r in rows if r["kind"] == "sorted" and abs(r["cr_aggregate"] / q50["cr_aggregate"] - 1) <= 0.15]
    out["sorted_near_q50"] = [{"s": r["s"], "e": r["e"], "cr": r["cr_aggregate"], "top1": r["top1"],
                               "diff_vs_curve": r["top1"] - interp_standard(std, r["cr_aggregate"])} for r in near]
    out["sorted_near_median_diff"] = float(np.median([x["diff_vs_curve"] for x in out["sorted_near_q50"]])) if near else None
    q = [r["quality"] for r in rows if r["kind"] == "standard"]
    out["spearman_quality_top1"] = float(spearmanr(q, [r["top1"] for r in rows if r["kind"] == "standard"]).statistic)
    out["ramps"] = [{"s": r["s"], "e": r["e"], "cr": r["cr_aggregate"], "top1": r["top1"]} for r in rows if r["kind"] == "ramp"]
    # Paired noise of each table near quality 50 against quality 50 on the same images.
    power = []
    for r in rows:
        if r["kind"] in ("sorted", "ramp") and abs(r["cr_aggregate"] / q50["cr_aggregate"] - 1) <= 0.15:
            j = r["index"]
            c50, cj = preds[i50] == labels, preds[j] == labels
            disc = float(np.mean(c50 != cj))
            sd_lp = float(np.std(lp[j] - lp[i50], ddof=1))
            power.append({"kind": r["kind"], "s": r["s"], "e": r["e"], "discordant_rate": disc, "sd_logp_diff": sd_lp,
                          "mean_logp_diff": float(np.mean(lp[j] - lp[i50])), "top1_diff": float(cj.mean() - c50.mean())})
    out["paired_noise_vs_q50"] = power
    if power:
        dmax = max(p["discordant_rate"] for p in power)
        sdmax = max(p["sd_logp_diff"] for p in power)
        out["mde_80pct_power"] = {str(n): {"top1_points": round(100 * Z * np.sqrt(dmax / n), 2), "logp_nats": round(Z * sdmax / np.sqrt(n), 4)}
                                  for n in (1000, 2000, 4000, 8000)}
        out["mde_inputs"] = {"discordant_rate_max": dmax, "sd_logp_diff_max": sdmax}
    out["seconds_per_setting_median"] = float(np.median([r["seconds"] for r in rows]))
    with integrity.open_new(os.path.join(d, "checks.json"), "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
