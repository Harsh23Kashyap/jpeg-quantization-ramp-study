"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/extension/run-1"

# ITU-T T.81 Annex K, Table K.1 (luminance), row-major. Standard qualities scale it with the IJG libjpeg formula
# (jcparam.c, jpeg_quality_scaling); check_projection.py compares the result with src/jpegq.py, the code that ran.
ANNEX_K_LUMA = [
    16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56,
    14, 17, 22, 29, 51, 87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92,
    49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99,
]

# id in results, label, role, claim holding the top-1 count and rate, claim holding the mean log-probability
SETTINGS = [
    ("q50", "Standard quality 50", "control", "C5", "C3", "C4"),
    ("ramp", "Ramp", "extension", "C5", "C3", "C4"),
    ("winner", "Sorted winner", "selected on development images", "C8", "C8", None),
    ("shuffled_ramp", "Shuffled ramp", "mechanism check", "C11", "C11", None),
    ("q55", "Standard quality 55", "standard curve", "C11", "C11", None),
    ("q60", "Standard quality 60", "standard curve", "C11", "C11", None),
]

# Registered paired comparisons (analysis.json keys), each tied to the claim that states it.
COMPARISONS = [
    {"a": "ramp", "b": "q50", "claim": "C1", "top1_claim": "C5", "logp": "primary_ramp_vs_q50_logp", "top1": "ramp_vs_q50_top1", "p_digits": 2, "top1_ci": True},
    {"a": "winner", "b": "q50", "claim": "C8", "top1_claim": "C8", "logp": "winner_vs_q50_logp", "top1": "winner_vs_q50_top1", "p_digits": 2, "top1_ci": True},
    {"a": "ramp", "b": "winner", "claim": "C9", "top1_claim": "C9", "logp": "ramp_vs_winner_logp", "top1": "ramp_vs_winner_top1", "p_digits": 3, "top1_ci": False},
]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load(rel):
    return json.load(open(os.path.join(PKG, rel)))


def ijg(table, quality):
    scale = 5000 // quality if quality < 50 else 200 - 2 * quality
    return [min(max((t * scale + 50) // 100, 1), 255) for t in table]


def shown(value, claim, claims):
    assert value in claims[claim]["display_values"], f"{value} is not a display value of {claim}"
    return value


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    assert load("results/rerun.json")["matched"] is True, "clean rerun did not match"
    claims_list = load("claims.json")["claims"]
    claims = {c["id"]: c for c in claims_list}
    analysis = load(f"{RUN}/analysis.json")
    recomputed = load("results/extension-run-1-validation.json")["recomputed"]
    rows = {}
    for line in open(os.path.join(PKG, RUN, "settings.jsonl")):
        row = json.loads(line)
        rows[row["name"]] = row

    settings = []
    for sid, label, role, c_top1, c_rate, c_logp in SETTINGS:
        row = rows[sid]
        count = recomputed["top1_count"][sid]
        assert count == round(row["top1"] * row["n"]), f"{sid} top-1 count differs between run and validation"
        table = row["table"] if "table" in row else ijg(ANNEX_K_LUMA, row["quality"])
        entry = {
            "id": sid, "label": label, "role": role, "n": row["n"], "top1_count": count, "cr_aggregate": analysis["cr_aggregate"][sid],
            "table": table, "table_source": "run settings.jsonl" if "table" in row else f"IJG scaling of Annex K luma at quality {row['quality']}",
            "shown": {"top1": shown(f"{count:,}", c_top1, claims), "n": shown(f"{row['n']:,}", c_top1, claims),
                      "rate": shown(f"{analysis['cr_aggregate'][sid]:.2f}", c_rate, claims)},
            "claims": sorted({c_top1, c_rate} | ({c_logp} if c_logp else set())),
        }
        if c_logp:
            entry["logp_mean"] = recomputed["logp_mean"][sid]
            entry["shown"]["logp"] = shown(f"{recomputed['logp_mean'][sid]:.3f}", c_logp, claims)
        settings.append(entry)

    comparisons = []
    for spec in COMPARISONS:
        lp, t1 = analysis[spec["logp"]], analysis[spec["top1"]]
        c, ct = spec["claim"], spec["top1_claim"]
        mc = t1["mcnemar"]
        item = {
            "a": spec["a"], "b": spec["b"], "claims": sorted({c, ct}),
            "logp": {"diff": lp["diff"], "ci95": lp["ci95"]},
            "top1": {"diff": t1["diff"], "mcnemar": mc},
            "shown": {
                "logp_diff": shown(f"{lp['diff']:+.4f}" if lp["diff"] > 0 else f"{lp['diff']:.4f}", c, claims),
                "logp_ci": [shown(f"{v:.4f}", c, claims) for v in lp["ci95"]],
                "top1_diff": shown(f"{t1['diff'] * 100:+.2f}" if t1["diff"] > 0 else f"{t1['diff'] * 100:.2f}", ct, claims),
                "a_only": shown(str(mc["a_only"]), ct, claims), "b_only": shown(str(mc["b_only"]), ct, claims),
                "p": shown(f"{mc['p_two_sided']:.{spec['p_digits']}f}", ct, claims),
            },
        }
        if spec["top1_ci"]:
            item["top1"]["ci95"] = t1["ci95"]
            item["shown"]["top1_ci"] = [shown(f"{v * 100:.2f}", ct, claims) for v in t1["ci95"]]
        comparisons.append(item)

    mech = analysis["mechanism_shuffled_vs_standard_top1"]
    mechanism = {
        "a": "shuffled_ramp", "against": ["q55", "q60"], "claims": ["C11"], "diff": mech["diff"], "ci95": mech["ci95"],
        "shown": {"below": shown(f"{-mech['diff'] * 100:.2f}", "C11", claims), "ci": [shown(f"{v * 100:.2f}", "C11", claims) for v in mech["ci95"]]},
    }
    verdict = {"primary": analysis["verdict_primary"], "top1": analysis["verdict_top1"], "claims": ["C2", "C6"]}

    data = {"schema": 1, "package_version": "1.0.0",
            "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims_list],
            "settings": settings, "comparisons": comparisons, "mechanism": mechanism, "verdict": verdict}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
