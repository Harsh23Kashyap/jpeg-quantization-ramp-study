"""Sealed extension run: ramp table against standard quality 50 and the development-selected sorted winner.

Usage: python scripts/run_extension.py <run_name>
Refuses to start if the seal in results/freeze.json is missing or broken, and refuses to reuse an output directory.
Phase A touches only the development slice and writes selection.json before any evaluation image is opened.
"""
import json
import os
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, PKG)
sys.path.insert(0, "../../toolkit")
from prt import integrity  # noqa: E402

COHORT_INDICES = (2, 3)       # within-class file index (files sorted by name) for the evaluation cohort
SELECT_EVERY = 3              # development images scored for winner selection: class index divisible by 3
N_CANDIDATES, MAX_DRAWS = 8, 400
S_RANGE, E_RANGE = (1, 6), (110, 170)
CR_BAND = 1.05                # candidates must have aggregate rate in [cr50, 1.05 * cr50] on the development slice
RAMP_S, RAMP_E = 2, range(100, 201)
SHUFFLE_SEED, DRAW_SEED = 7, 2026


def check_ready(pkg=PKG):
    """Problems that block the run: no seal, or any sealed file changed."""
    if not os.path.exists(os.path.join(pkg, "results/freeze.json")):
        return ["no seal: results/freeze.json missing"]
    return integrity.check_seal(pkg)


def make_out_dir(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    os.mkdir(path)  # FileExistsError if the run directory exists
    return path


def aggregate_cr(images, pool, jpegq, **kw):
    sizes = list(pool.map(lambda im: len(jpegq.encode(im, **kw)), images))
    return sum(im.size[0] * im.size[1] * 3 for im in images) / sum(sizes)


def select(model, dev_all, dev_sel, labels_sel, pool, jpegq, pipeline):
    cr50 = aggregate_cr(dev_all, pool, jpegq, quality=50)
    ramp_e = next(e for e in RAMP_E if aggregate_cr(dev_all, pool, jpegq, table=jpegq.ramp(RAMP_S, e)) >= cr50)
    ramp = jpegq.ramp(RAMP_S, ramp_e)
    rng, cands, draws = np.random.default_rng(DRAW_SEED), [], 0
    while len(cands) < N_CANDIDATES and draws < MAX_DRAWS:
        draws += 1
        s, e = int(rng.integers(S_RANGE[0], S_RANGE[1] + 1)), int(rng.integers(E_RANGE[0], E_RANGE[1] + 1))
        t = jpegq.sorted_random(rng, s, e)
        cr = aggregate_cr(dev_all, pool, jpegq, table=t)
        if cr50 <= cr <= CR_BAND * cr50:
            cands.append({"s": s, "e": e, "table": t, "cr_dev": cr})
    pred50, _, _, lp50 = pipeline.score(model, dev_sel, quality=50, labels=labels_sel, pool=pool)
    acc50 = float((pred50 == labels_sel).mean())
    for c in cands:
        pred, _, _, lp = pipeline.score(model, dev_sel, table=c["table"], labels=labels_sel, pool=pool)
        c["top1_sel"], c["logp_sel"] = float((pred == labels_sel).mean()), float(lp.mean())
    winner = max(cands, key=lambda c: (c["top1_sel"], c["logp_sel"])) if cands else None
    shuffled = [ramp[i] for i in np.random.default_rng(SHUFFLE_SEED).permutation(64)]
    return {"cr50_dev": cr50, "acc50_sel": acc50, "logp50_sel": float(lp50.mean()), "ramp": {"s": RAMP_S, "e": ramp_e, "table": ramp},
            "candidates": cands, "draws": draws, "winner": winner, "shuffled_ramp": shuffled,
            "n_dev_all": len(dev_all), "n_dev_sel": len(dev_sel)}


def main():
    problems = check_ready()
    if problems:
        sys.exit("refusing to run: " + "; ".join(problems))
    from src import jpegq, pipeline
    run = sys.argv[1]
    out = make_out_dir(os.path.join(PKG, "results/extension", run))
    t0 = time.time()
    sp = pipeline.split()
    dev_all = [pipeline.prepare(p) for p, _, _ in sp["dev"]]
    sel_idx = [i for i, d in enumerate(sp["dev"]) if d[1] % SELECT_EVERY == 0]
    dev_sel, labels_sel = [dev_all[i] for i in sel_idx], np.array([sp["dev"][i][1] for i in sel_idx])
    model = pipeline.load_model()
    with ThreadPoolExecutor(8) as pool:
        sel = select(model, dev_all, dev_sel, labels_sel, pool, jpegq, pipeline)
        with integrity.open_new(os.path.join(out, "selection.json"), "x") as f:
            json.dump(sel, f, indent=1)
        if sel["winner"] is None:
            sys.exit("no sorted candidate reached the compression band; see selection.json")
        del dev_all, dev_sel
        cohort = [d for d in sp["eval"] if d[2] in COHORT_INDICES]
        labels = np.array([d[1] for d in cohort])
        images = [pipeline.prepare(p) for p, _, _ in cohort]
        cr_shuf = aggregate_cr(images, pool, jpegq, table=sel["shuffled_ramp"])
        std_cr = {q: aggregate_cr(images, pool, jpegq, quality=q) for q in range(5, 100, 5)}
        # standard qualities whose cohort rates bracket the shuffled ramp's rate (rate falls as quality rises)
        q_lo = max((q for q in std_cr if std_cr[q] >= cr_shuf), default=5)
        q_hi = min((q for q in std_cr if std_cr[q] <= cr_shuf), default=95)
        settings = {"q50": {"quality": 50}, "ramp": {"table": sel["ramp"]["table"]}, "winner": {"table": sel["winner"]["table"]},
                    "shuffled_ramp": {"table": sel["shuffled_ramp"]}, f"q{q_lo}": {"quality": q_lo}, f"q{q_hi}": {"quality": q_hi}}
        arrays = {"labels": labels, "files": np.array([os.path.relpath(p, pipeline.DATA_DIR) for p, _, _ in cohort])}
        with integrity.open_new(os.path.join(out, "settings.jsonl"), "x") as log:
            for name, kw in settings.items():
                t = time.time()
                pred, jb, rb, lp = pipeline.score(model, images, labels=labels, pool=pool, **kw)
                rec = {"name": name, **{k: v for k, v in kw.items()}, "n": len(images), "top1": float((pred == labels).mean()),
                       "cr_aggregate": float(rb.sum() / jb.sum()), "logp_mean": float(lp.mean()), "seconds": round(time.time() - t, 3)}
                log.write(json.dumps(rec) + "\n"); log.flush()
                integrity.append_progress(os.path.join(out, "progress.jsonl"), {k: rec[k] for k in ("name", "top1", "cr_aggregate", "seconds")})
                arrays[f"pred_{name}"], arrays[f"logp_{name}"], arrays[f"bytes_{name}"] = pred, lp, jb
                arrays["raw_bytes"] = rb
    with integrity.open_new(os.path.join(out, "scores.npz"), "xb") as f:
        np.savez_compressed(f, **arrays)
    with integrity.open_new(os.path.join(out, "meta.json"), "x") as f:
        json.dump({"n_cohort": len(cohort), "cr_shuffled_cohort": cr_shuf, "q_bracket": [q_lo, q_hi],
                   "std_cr_cohort": std_cr, "total_seconds": round(time.time() - t0, 1)}, f, indent=1)


if __name__ == "__main__":
    main()
