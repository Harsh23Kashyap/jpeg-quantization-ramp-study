"""Independent validator for results/extension/run-1.

Written from PROTOCOL.md and the raw run outputs only; it does not import src/ or scripts/.
Usage: python -B validate/validate_extension.py run-1 [output path]
"""
import copy
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# AMENDMENT-1: same cache root rule as src/cache_root.py, restated here so the validator imports nothing from src/
CACHE = os.path.abspath(os.environ.get("STUDY_CACHE_ROOT") or os.path.join(PKG, "..", "..", "cache"))
DATA = os.path.join(CACHE, "datasets/imagenetv2-matched-frequency")
IMG_ROOT = os.path.join(DATA, "imagenetv2-matched-frequency-format-val")
ARCHIVE_SHA256 = "f0c37fdf925916b19ea1323cd9a2208cdb6959ba2c32eef2a7fc393835c9ca7c"
SETTINGS = ["q50", "ramp", "winner", "shuffled_ramp", "q55", "q60"]
N_CLASSES, COHORT_IDX, SELECT_EVERY = 1000, (2, 3), 3
B, SEED = 10000, 0
MARGIN_LOGP, MARGIN_TOP1 = 0.04, 0.02
CI_TOL = 0.0025  # Monte Carlo spread between two 10,000-resample bootstraps is about 0.0005 nats
FLOAT_TOL = 1e-6
SEALED_INPUTS = ["PROTOCOL.md", "scripts/run_extension.py", "src/pipeline.py", "src/jpegq.py", "environment/uv.lock"]


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def zigzag():
    order = []
    for d in range(15):
        rows = range(min(d, 7), max(0, d - 7) - 1, -1) if d % 2 == 0 else range(max(0, d - 7), min(d, 7) + 1)
        order += [r * 8 + (d - r) for r in rows]
    return order


ZZ = zigzag()


def ramp_table(s, e):
    t = [0] * 64
    for k, pos in enumerate(ZZ):
        t[pos] = int(math.floor(s + (e - s) * (k + 1) / 65 + 0.5))
    return t


def mcnemar_p(b, c):
    n, k = b + c, min(b, c)
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def class_bootstrap(values, classes):
    """Class-clustered percentile bootstrap of the image mean; classes hold equal image counts."""
    uniq, inv = np.unique(classes, return_inverse=True)
    sums = np.bincount(inv, weights=values, minlength=len(uniq))
    counts = np.bincount(inv, minlength=len(uniq))
    rng = np.random.default_rng(SEED)
    idx = rng.integers(0, len(uniq), size=(B, len(uniq)))
    stats = sums[idx].sum(axis=1) / counts[idx].sum(axis=1)
    return {"ci95": [float(np.percentile(stats, 2.5)), float(np.percentile(stats, 97.5))],
            "ci90": [float(np.percentile(stats, 5)), float(np.percentile(stats, 95))]}


def load(run):
    d = os.path.join(PKG, "results/extension", run)
    z = np.load(os.path.join(d, "scores.npz"), allow_pickle=False)
    arrays = {k: z[k] for k in z.files}
    with open(os.path.join(d, "settings.jsonl")) as f:
        settings = {r["name"]: r for r in map(json.loads, filter(str.strip, f))}
    with open(os.path.join(d, "progress.jsonl")) as f:
        progress = [json.loads(x) for x in f if x.strip()]
    docs = {}
    for name in ("selection.json", "meta.json", "analysis.json"):
        with open(os.path.join(d, name)) as f:
            docs[name] = json.load(f)
    with open(os.path.join(PKG, "results/extension-run.json")) as f:
        docs["extension-run.json"] = json.load(f)
    return {"run": run, "arrays": arrays, "settings": settings, "progress": progress, **docs}


def cohort_listing():
    listing = {}
    for c in range(N_CLASSES):
        listing[c] = sorted(os.listdir(os.path.join(IMG_ROOT, str(c))))
    return listing


def outcome(lo95_shape, ci90_equiv_winner, lo95_search, ci90_null, margin):
    fired = []
    if lo95_shape > 0 and -margin < ci90_equiv_winner[0] and ci90_equiv_winner[1] < margin:
        fired.append("shape explains")
    if lo95_search > margin:
        fired.append("search adds")
    if -margin < ci90_null[0] and ci90_null[1] < margin:
        fired.append("no held-out gain from shape")
    return fired


def run_checks(D, listing):
    checks, rec = [], {}

    def check(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    a, st, sel, meta, an = D["arrays"], D["settings"], D["selection.json"], D["meta.json"], D["analysis.json"]
    files, labels = a["files"], a["labels"]
    n = len(files)
    check("cohort size 2,000", n == 2000 and all(len(a[f"{p}_{s}"]) == n for s in SETTINGS for p in ("pred", "logp", "bytes"))
          and len(labels) == n and len(a["raw_bytes"]) == n, f"n = {n}")
    folder = np.array([int(str(f).split("/")[0]) for f in files])
    check("label equals class folder for every image", np.array_equal(folder, labels),
          f"{int((folder != labels).sum())} of {n} differ")
    expected = [f"{c}/{listing[c][i]}" for c in range(N_CLASSES) for i in COHORT_IDX]
    check("cohort membership and order follow the rule (sorted names, index 2 and 3 of each class)",
          [str(f) for f in files] == expected,
          f"{sum(1 for x, y in zip(map(str, files), expected) if x != y)} of {len(expected)} positions differ")
    reserved = {f"{c}/{listing[c][i]}" for c in range(N_CLASSES) for i in (0, 1)}
    check("cohort shares no image with the development slice (index 0) or the reserved index 1",
          not (set(map(str, files)) & reserved))
    check("every class folder holds 10 images", all(len(v) == 10 for v in listing.values()))

    correct = {s: a[f"pred_{s}"] == labels for s in SETTINGS}
    raw_total = int(a["raw_bytes"].sum())
    rec["top1_count"], rec["cr_aggregate"], rec["logp_mean"] = {}, {}, {}
    for s in SETTINGS:
        cnt = int(correct[s].sum())
        cr = raw_total / int(a[f"bytes_{s}"].sum())
        lm = float(np.mean(a[f"logp_{s}"].astype(np.float64)))
        rec["top1_count"][s], rec["cr_aggregate"][s], rec["logp_mean"][s] = cnt, cr, lm
        r = st.get(s, {})
        check(f"{s}: top-1 count matches settings.jsonl", r.get("n") == n and abs(r.get("top1", -1) * n - cnt) < 1e-6,
              f"recomputed {cnt} of {n}, reported {r.get('top1')}")
        check(f"{s}: aggregate rate matches settings.jsonl", abs(r.get("cr_aggregate", -1) - cr) < 1e-9,
              f"recomputed {cr:.6f}, reported {r.get('cr_aggregate')}")
        check(f"{s}: mean true-class log-probability matches settings.jsonl", abs(r.get("logp_mean", 1) - lm) < FLOAT_TOL,
              f"recomputed {lm:.7f}, reported {r.get('logp_mean')}")
        lp = a[f"logp_{s}"]
        check(f"{s}: log-probabilities finite and at most 0", bool(np.all(np.isfinite(lp)) and np.all(lp <= 1e-6)))
        bad_a = int(np.sum(correct[s] & (lp < -math.log(1000) - 1e-4)))
        bad_b = int(np.sum((lp > -math.log(2) + 1e-4) & ~correct[s]))
        check(f"{s}: predictions agree with log-probabilities (correct implies p >= 1/1000; p > 1/2 implies correct)",
              bad_a == 0 and bad_b == 0, f"{bad_a} and {bad_b} violations of {n}")
        prog = next((p for p in D["progress"] if p.get("name") == s), {})
        check(f"{s}: progress.jsonl agrees with settings.jsonl",
              prog.get("top1") == r.get("top1") and prog.get("cr_aggregate") == r.get("cr_aggregate"))
    for q in ("50", "55", "60"):
        check(f"meta std_cr_cohort[{q}] matches the recomputed q{q} rate", abs(meta["std_cr_cohort"][q] - rec["cr_aggregate"][f"q{q}"]) < 1e-9)
    check("meta shuffled-ramp rate matches the recomputed rate", abs(meta["cr_shuffled_cohort"] - rec["cr_aggregate"]["shuffled_ramp"]) < 1e-9)
    grid = sorted((int(q), v) for q, v in meta["std_cr_cohort"].items())
    check("standard grid is 5 to 95 in steps of 5 with rates falling as quality rises",
          [q for q, _ in grid] == list(range(5, 100, 5)) and all(grid[i][1] > grid[i + 1][1] for i in range(len(grid) - 1)))
    cr_sh = rec["cr_aggregate"]["shuffled_ramp"]
    bracket = next(([qa, qb] for (qa, ca), (qb, cb) in zip(grid, grid[1:]) if ca >= cr_sh >= cb), None)
    check("bracketing qualities are the adjacent grid pair around the shuffled-ramp rate",
          bracket == list(meta["q_bracket"]) and bracket == [55, 60], f"recomputed {bracket}, reported {meta['q_bracket']}")

    cr50 = rec["cr_aggregate"]["q50"]
    rm = {s: rec["cr_aggregate"][s] >= 0.99 * cr50 for s in ("ramp", "winner")}
    rec["rate_match"] = rm
    check("rate match: ramp and winner at least 0.99 times quality 50 on the cohort", all(rm.values()) and an["cr_check"] == rm)

    ramp = sel["ramp"]
    check("ramp table is the rounded line s + (e - s)(k + 1)/65 along the zig-zag path",
          ramp["s"] == 2 and 100 <= ramp["e"] <= 200 and ramp["table"] == ramp_table(ramp["s"], ramp["e"]),
          f"s = {ramp['s']}, e = {ramp['e']}")
    cands = sel["candidates"]
    band = [sel["cr50_dev"], 1.05 * sel["cr50_dev"]]
    check("candidates: 1 to 8 kept within 400 draws, each in the rate band [cr50, 1.05 cr50]",
          1 <= len(cands) <= 8 and sel["draws"] <= 400 and all(band[0] <= c["cr_dev"] <= band[1] for c in cands),
          f"{len(cands)} kept of {sel['draws']} draws")
    check("candidates: s in 1 to 6, e in 110 to 170, values sorted along the zig-zag path and inside [s, e]",
          all(1 <= c["s"] <= 6 and 110 <= c["e"] <= 170
              and all(c["table"][ZZ[k]] <= c["table"][ZZ[k + 1]] for k in range(63))
              and c["s"] <= min(c["table"]) and max(c["table"]) <= c["e"] for c in cands))
    check("selection counts are whole images out of 334",
          sel["n_dev_sel"] == sum(1 for c in range(N_CLASSES) if c % SELECT_EVERY == 0) == 334 and sel["n_dev_all"] == 1000
          and all(abs(c["top1_sel"] * 334 - round(c["top1_sel"] * 334)) < 1e-6 for c in cands)
          and abs(sel["acc50_sel"] * 334 - round(sel["acc50_sel"] * 334)) < 1e-6)
    best = max(cands, key=lambda c: (c["top1_sel"], c["logp_sel"]))
    check("winner is the candidate with the highest selection top-1, ties broken by log-probability",
          best["table"] == sel["winner"]["table"])
    check("shuffled ramp is a permutation of the ramp's 64 values", sorted(sel["shuffled_ramp"]) == sorted(ramp["table"])
          and sel["shuffled_ramp"] != ramp["table"])
    check("tables used in phase B are the selected tables",
          st["ramp"].get("table") == ramp["table"] and st["winner"].get("table") == sel["winner"]["table"]
          and st["shuffled_ramp"].get("table") == sel["shuffled_ramp"]
          and st["q50"].get("quality") == 50 and st["q55"].get("quality") == 55 and st["q60"].get("quality") == 60)
    gain_sel = (round(sel["winner"]["top1_sel"] * 334) - round(sel["acc50_sel"] * 334)) / 334
    gain_coh = (rec["top1_count"]["winner"] - rec["top1_count"]["q50"]) / n
    rec["winner_shrinkage_points"] = {"selection": 100 * gain_sel, "cohort": 100 * gain_coh}

    lp = {s: a[f"logp_{s}"].astype(np.float64) for s in SETTINGS}
    c = {s: correct[s].astype(np.float64) for s in SETTINGS}
    contrasts = {
        "primary_ramp_vs_q50_logp": lp["ramp"] - lp["q50"],
        "ramp_vs_winner_logp": lp["ramp"] - lp["winner"],
        "winner_vs_q50_logp": lp["winner"] - lp["q50"],
        "ramp_vs_q50_top1": c["ramp"] - c["q50"],
        "winner_vs_q50_top1": c["winner"] - c["q50"],
        "ramp_vs_winner_top1": c["ramp"] - c["winner"],
    }
    cr = rec["cr_aggregate"]
    w = (cr["q55"] - cr_sh) / (cr["q55"] - cr["q60"])
    contrasts["mechanism_shuffled_vs_standard_top1"] = c["shuffled_ramp"] - ((1 - w) * c["q55"] + w * c["q60"])
    rec["contrasts"] = {}
    for name, v in contrasts.items():
        r = {"diff": float(v.mean()), **class_bootstrap(v, labels)}
        rep = an.get(name, {})
        ok = abs(rep.get("diff", 99) - r["diff"]) < FLOAT_TOL and all(
            abs(rep.get(k, [99, 99])[i] - r[k][i]) < CI_TOL for k in ("ci95", "ci90") for i in (0, 1))
        check(f"{name}: mean matches analysis.json and intervals within {CI_TOL}", ok,
              f"recomputed {r['diff']:.6f} {r['ci95']}, reported {rep.get('diff')} {rep.get('ci95')}")
        if name.endswith("top1") and not name.startswith("mechanism"):
            x, y = name.split("_vs_")[0], name.split("_vs_")[1].rsplit("_", 1)[0]
            b_, c_ = int(np.sum(correct[x] & ~correct[y])), int(np.sum(~correct[x] & correct[y]))
            r["mcnemar"] = {"a_only": b_, "b_only": c_, "p_two_sided": mcnemar_p(b_, c_)}
            m = rep.get("mcnemar", {})
            check(f"{name}: McNemar counts and exact p match", m.get("a_only") == b_ and m.get("b_only") == c_
                  and abs(m.get("p_two_sided", 9) - r["mcnemar"]["p_two_sided"]) < 1e-9, f"{b_} against {c_}")
        rec["contrasts"][name] = r
    rec["mechanism_weight_hi"] = w
    check("mechanism interpolation weight matches", abs(an["mechanism_shuffled_vs_standard_top1"]["weight_hi"] - w) < 1e-9)
    disc = rec["contrasts"]["ramp_vs_q50_top1"]["mcnemar"]
    nd = disc["a_only"] + disc["b_only"]
    check("discordant-pair count and floor of 50", an["discordant_pairs_ramp_q50"] == nd and an["top1_informative"] == (nd >= 50), f"{nd}")

    R = rec["contrasts"]
    fired_logp = outcome(R["primary_ramp_vs_q50_logp"]["ci95"][0], R["ramp_vs_winner_logp"]["ci90"],
                         -R["ramp_vs_winner_logp"]["ci95"][1], R["primary_ramp_vs_q50_logp"]["ci90"], MARGIN_LOGP)
    fired_top1 = outcome(R["ramp_vs_q50_top1"]["ci95"][0], R["ramp_vs_winner_top1"]["ci90"],
                         -R["ramp_vs_winner_top1"]["ci95"][1], R["ramp_vs_q50_top1"]["ci90"], MARGIN_TOP1)
    rec["outcome_rules_fired"] = {"logp": fired_logp, "top1": fired_top1}
    for key, fired in (("verdict_primary", fired_logp), ("verdict_top1", fired_top1)):
        want = fired[0] if len(fired) == 1 else "inconclusive"
        check(f"{key} follows the registered outcome rules", str(an.get(key, "")).startswith(want), f"rules fired: {fired}")
    target_met = R["primary_ramp_vs_q50_logp"]["ci95"][0] > 0
    rec["primary_target_met"] = target_met
    check("mechanism prediction (95% upper bound below 0) recomputed", R["mechanism_shuffled_vs_standard_top1"]["ci95"][1] < 0
          and an["mechanism_shuffled_vs_standard_top1"]["ci95"][1] < 0)
    if any(f"results/extension/{D['run']}/" in o for o in D["extension-run.json"].get("outputs", [])):
        er = D["extension-run.json"]["primary_endpoint"]
        check("extension-run.json primary endpoint matches the recomputation",
              abs(er["diff"] - R["primary_ramp_vs_q50_logp"]["diff"]) < FLOAT_TOL and er["target_met"] == target_met
              and all(abs(er["ci95"][i] - R["primary_ramp_vs_q50_logp"]["ci95"][i]) < CI_TOL for i in (0, 1)))
    return checks, rec


def hash_checks(run):
    out = []
    with open(os.path.join(DATA, "archive.sha256")) as f:
        got = f.read().split()[0]
    out.append({"name": "dataset archive sha256 matches PROTOCOL.md", "ok": got == ARCHIVE_SHA256, "detail": got})
    import gzip
    with gzip.open(os.path.join(PKG, "results/receipts", f"extension-{run}.json.gz")) as f:
        receipt = json.load(f)
    with open(os.path.join(PKG, "results/freeze.json")) as f:
        seal = json.load(f)["files"]
    rin = receipt["input_sha256"]
    rin = json.loads(rin) if isinstance(rin, str) else rin
    for rel in SEALED_INPUTS:
        now = sha256(os.path.join(PKG, rel))
        at_run = rin.get(os.path.join(PKG, rel))
        out.append({"name": f"{rel}: hash at run time equals the seal and the file today",
                    "ok": at_run == seal.get(rel) == now, "detail": now[:16]})
    out.append({"name": "runner receipt exit code 0", "ok": receipt["returncode"] == 0 and not receipt["timed_out"]})
    return out


def corruptions(D, listing):
    rng = np.random.default_rng(1)
    first_correct = int(np.flatnonzero(D["arrays"]["pred_q50"] == D["arrays"]["labels"])[0])
    tests = []

    def mutate(name, fn):
        E = copy.deepcopy(D)
        E["arrays"] = {k: v.copy() for k, v in D["arrays"].items()}
        fn(E)
        checks, _ = run_checks(E, listing)
        failed = [c["name"] for c in checks if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:4], "n_failed": len(failed)})

    def reorder_rows(E):
        p = rng.permutation(2000)
        for k in ("pred_ramp", "logp_ramp", "bytes_ramp"):
            E["arrays"][k] = E["arrays"][k][p]

    def swap_images(E):
        for k in ("files", "labels"):
            E["arrays"][k][[0, 2]] = E["arrays"][k][[2, 0]]

    def score_change(E):
        E["arrays"]["logp_ramp"][10] += 0.5

    def pred_change(E):
        a = E["arrays"]
        a["pred_q50"][first_correct] = (a["labels"][first_correct] + 1) % 1000

    def membership_swap(E):
        E["arrays"]["files"][6] = f"3/{listing[3][4]}"

    def membership_drop(E):
        for k in list(E["arrays"]):
            E["arrays"][k] = E["arrays"][k][1:]

    def label_flip(E):
        E["arrays"]["labels"][5] = (E["arrays"]["labels"][5] + 1) % 1000

    def summary_top1(E):
        E["settings"]["ramp"]["top1"] = 1136 / 2000

    def summary_primary(E):
        E["analysis.json"]["primary_ramp_vs_q50_logp"]["ci95"][0] = 0.001

    def winner_swap(E):
        E["selection.json"]["winner"] = copy.deepcopy(next(c for c in E["selection.json"]["candidates"]
                                                           if c["table"] != D["selection.json"]["winner"]["table"]))

    mutate("reorder: permute the ramp rows against the image list", reorder_rows)
    mutate("reorder: swap two images of different classes in the file and label lists", swap_images)
    mutate("score change: +0.5 nats on one ramp log-probability", score_change)
    mutate("score change: one correct quality-50 prediction made wrong", pred_change)
    mutate("membership change: replace one cohort image with an index-4 image", membership_swap)
    mutate("membership change: drop one image from every array", membership_drop)
    mutate("label flip: one label moved to the next class", label_flip)
    mutate("summary change: ramp top-1 in settings.jsonl raised by 1 image", summary_top1)
    mutate("summary change: primary 95% lower bound in analysis.json set above 0", summary_primary)
    mutate("selection change: winner replaced by another candidate", winner_swap)
    return tests


def main():
    run = sys.argv[1] if len(sys.argv) > 1 else "run-1"
    rel_inputs = [f"results/extension/{run}/{f}" for f in
                  ("scores.npz", "settings.jsonl", "progress.jsonl", "selection.json", "meta.json", "analysis.json")]
    rel_inputs += ["results/extension-run.json", f"results/receipts/extension-{run}.json.gz", "results/freeze.json", "PROTOCOL.md"]
    D, listing = load(run), cohort_listing()
    checks, rec = run_checks(D, listing)
    checks += hash_checks(run)
    tests = corruptions(D, listing)
    out = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "run": run,
        "inputs": {r: sha256(os.path.join(PKG, r)) for r in rel_inputs},
        "passed": all(c["ok"] for c in checks) and all(t["rejected"] for t in tests),
        "n_checks": len(checks),
        "n_checks_ok": sum(c["ok"] for c in checks),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": {"primary_endpoint": rec["contrasts"]["primary_ramp_vs_q50_logp"]["diff"], **rec},
        "bootstrap": {"unit": "class", "resamples": B, "seed": SEED, "rng": "numpy default_rng", "method": "percentile",
                      "interval_tolerance_vs_producer": CI_TOL},
        "not_checked": [
            "ramp end point e = 135 as the smallest rate-matching integer: needs re-encoding the 1,000 development images",
            "candidate draws reproduce from seed 2026 and the shuffle from seed 7: the protocol does not fix the generator calls",
            "per-image encoded sizes and log-probabilities themselves: checking them needs re-encoding and re-scoring (the rerun)",
            "rates of standard qualities other than 50, 55 and 60: only their aggregates were saved",
        ],
    }
    dest = sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", f"extension-{run}-validation.json")
    with open(dest, "x") as f:
        json.dump(out, f, indent=1)
    print(f"passed={out['passed']} checks {out['n_checks_ok']}/{out['n_checks']} "
          f"corruptions rejected {sum(t['rejected'] for t in tests)}/{len(tests)} -> {os.path.relpath(dest, PKG)}")
    for c in checks:
        if not c["ok"]:
            print("FAILED:", c["name"], c["detail"])
    for t in tests:
        if not t["rejected"]:
            print("NOT REJECTED:", t["name"])


if __name__ == "__main__":
    main()
