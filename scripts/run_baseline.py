"""Development-slice baseline: standard JPEG qualities, sorted random, uniform random and ramp tables, scored by ResNet50 top-1.

Usage: python scripts/run_baseline.py <run_name> [--every 3] [--sorted 30] [--uniform 10]
Writes results/baseline/<run_name>/ and refuses to overwrite it.
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402
from src import jpegq, pipeline  # noqa: E402

PLANS = {
    # dev-01: stopped after 3 of 72 settings (time); kept for its log.
    "full": dict(qualities=range(10, 101, 5), s_range=(1, 20), e_range=(40, 200), ramps=[(2, e) for e in range(60, 181, 10)]),
    # dev-02: reduced plan written before it ran, draws focused near the quality-50 compression rate.
    "small": dict(qualities=range(20, 81, 10), s_range=(1, 6), e_range=(110, 170), ramps=[(2, 140), (4, 120)]),
}


def settings(n_sorted, n_uniform, plan="full"):
    P = PLANS[plan]
    out = [{"kind": "standard", "quality": q} for q in P["qualities"]]
    (s0, s1), (e0, e1) = P["s_range"], P["e_range"]
    rng = np.random.default_rng(20201)
    for i in range(n_sorted):
        s = int(rng.integers(s0, s1 + 1)); e = int(rng.integers(e0, e1 + 1))
        out.append({"kind": "sorted", "s": s, "e": e, "table": jpegq.sorted_random(rng, s, e)})
    rng = np.random.default_rng(20202)
    for i in range(n_uniform):
        s = int(rng.integers(s0, s1 + 1)); e = int(rng.integers(e0, e1 + 1))
        out.append({"kind": "uniform", "s": s, "e": e, "table": jpegq.uniform_random(rng, s, e)})
    for s, e in P["ramps"]:
        out.append({"kind": "ramp", "s": s, "e": e, "table": jpegq.ramp(s, e)})
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("run_name")
    ap.add_argument("--every", type=int, default=3, help="keep dev images whose class index is divisible by this")
    ap.add_argument("--sorted", type=int, default=30)
    ap.add_argument("--uniform", type=int, default=10)
    ap.add_argument("--limit", type=int, default=0, help="first N settings only (timing probe)")
    ap.add_argument("--plan", default="full", choices=sorted(PLANS))
    a = ap.parse_args()
    out = os.path.join(PKG, "results/baseline", a.run_name)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    os.mkdir(out)  # fails if the run directory already exists
    torch.manual_seed(0)
    dev = [d for d in pipeline.split()["dev"] if d[1] % a.every == 0]
    labels = np.array([d[1] for d in dev])
    t0 = time.time()
    images = [pipeline.prepare(p) for p, _, _ in dev]
    prep_s = time.time() - t0
    model = pipeline.load_model()
    cfgs = settings(a.sorted, a.uniform, a.plan)
    if a.limit:
        cfgs = cfgs[:a.limit]
    preds, sizes, lps = [], [], []
    with ThreadPoolExecutor(8) as pool, integrity.open_new(os.path.join(out, "settings.jsonl"), "x") as log:
        for i, c in enumerate(cfgs):
            t = time.time()
            pred, jb, rb, lp = pipeline.score(model, images, table=c.get("table"), quality=c.get("quality"), labels=labels, pool=pool)
            rec = dict(c, index=i, n=len(images), top1=float((pred == labels).mean()),
                       cr_aggregate=float(rb.sum() / jb.sum()), cr_mean=float((rb / jb).mean()),
                       seconds=round(time.time() - t, 3))
            log.write(json.dumps(rec) + "\n"); log.flush()
            integrity.append_progress(os.path.join(out, "progress.jsonl"), {"i": i, "kind": c["kind"], "top1": rec["top1"], "cr": rec["cr_aggregate"], "s": rec["seconds"]})
            preds.append(pred); sizes.append(jb); lps.append(lp)
    with integrity.open_new(os.path.join(out, "preds.npz"), "xb") as f:
        np.savez_compressed(f, labels=labels, preds=np.stack(preds), jpeg_bytes=np.stack(sizes), logp_true=np.stack(lps),
                            files=np.array([os.path.relpath(p, pipeline.DATA_DIR) for p, _, _ in dev]))
    with integrity.open_new(os.path.join(out, "meta.json"), "x") as f:
        json.dump({"n_images": len(images), "n_settings": len(cfgs), "prepare_seconds": round(prep_s, 2),
                   "total_seconds": round(time.time() - t0, 2), "torch_threads": torch.get_num_threads(),
                   "torch": torch.__version__}, f, indent=1)


if __name__ == "__main__":
    main()
