"""Compare every field in dist/data.json back to claims.json, results/ and the table code that ran. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
RUN = os.path.join(PKG, "results", "extension", "run-1")


def sealed_table_code():
    """STD_LUMA and ijg_scale taken from src/jpegq.py, the sealed module that encoded every image (read, not imported: it needs numpy)."""
    import ast
    tree = ast.parse(open(os.path.join(PKG, "src", "jpegq.py")).read())
    keep = [n for n in tree.body if (isinstance(n, ast.Assign) and n.targets[0].id == "STD_LUMA") or (isinstance(n, ast.FunctionDef) and n.name == "ijg_scale")]
    scope = {}
    exec(compile(ast.Module(body=keep, type_ignores=[]), "jpegq.py", "exec"), scope)
    return scope["STD_LUMA"], scope["ijg_scale"]


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    analysis = json.load(open(os.path.join(RUN, "analysis.json")))
    recomputed = json.load(open(os.path.join(PKG, "results", "extension-run-1-validation.json")))["recomputed"]
    rows = {json.loads(line)["name"]: json.loads(line) for line in open(os.path.join(RUN, "settings.jsonl"))}
    std_luma, ijg_scale = sealed_table_code()
    problems = []

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the data")
    if [c["id"] for c in data["claims"]] != list(claims):
        problems.append("claim ids or their order differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c[k] for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")

    if sorted(s["id"] for s in data["settings"]) != sorted(rows):
        problems.append("settings differ from the run's settings.jsonl")
    for s in data["settings"]:
        row = rows[s["id"]]
        table = row["table"] if "table" in row else ijg_scale(std_luma, row["quality"])
        if s["table"] != table or len(table) != 64:
            problems.append(f"{s['id']}: table differs from the run")
        if s["top1_count"] != recomputed["top1_count"][s["id"]] or s["top1_count"] != round(row["top1"] * row["n"]) or s["n"] != row["n"]:
            problems.append(f"{s['id']}: top-1 count differs")
        if s["cr_aggregate"] != analysis["cr_aggregate"][s["id"]] or abs(row["cr_aggregate"] - s["cr_aggregate"]) > 1e-9:
            problems.append(f"{s['id']}: compression rate differs")
        if "logp_mean" in s and s["logp_mean"] != recomputed["logp_mean"][s["id"]]:
            problems.append(f"{s['id']}: mean log-probability differs")
        expected = {"top1": f"{s['top1_count']:,}", "n": f"{s['n']:,}", "rate": f"{s['cr_aggregate']:.2f}"}
        if "logp_mean" in s:
            expected["logp"] = f"{s['logp_mean']:.3f}"
        if s["shown"] != expected:
            problems.append(f"{s['id']}: shown strings differ from the values")
        backed = {v for cid in s["claims"] for v in claims[cid]["display_values"]}
        problems += [f"{s['id']}: {v} not backed by {s['claims']}" for v in s["shown"].values() if v not in backed]

    keys = {("ramp", "q50"): ("primary_ramp_vs_q50_logp", "ramp_vs_q50_top1"), ("winner", "q50"): ("winner_vs_q50_logp", "winner_vs_q50_top1"),
            ("ramp", "winner"): ("ramp_vs_winner_logp", "ramp_vs_winner_top1")}
    for cmp in data["comparisons"]:
        lp_key, t1_key = keys[(cmp["a"], cmp["b"])]
        lp, t1 = analysis[lp_key], analysis[t1_key]
        if cmp["logp"]["diff"] != lp["diff"] or cmp["logp"]["ci95"] != lp["ci95"]:
            problems.append(f"{cmp['a']} vs {cmp['b']}: log-probability contrast differs")
        if cmp["top1"]["diff"] != t1["diff"] or cmp["top1"]["mcnemar"] != t1["mcnemar"] or cmp["top1"].get("ci95", t1["ci95"]) != t1["ci95"]:
            problems.append(f"{cmp['a']} vs {cmp['b']}: top-1 contrast differs")
        backed = {v for cid in cmp["claims"] for v in claims[cid]["display_values"]}
        flat = [v for v in cmp["shown"].values() for v in (v if isinstance(v, list) else [v])]
        problems += [f"{cmp['a']} vs {cmp['b']}: {v} not backed" for v in flat if v not in backed]

    mech, src = data["mechanism"], analysis["mechanism_shuffled_vs_standard_top1"]
    if mech["diff"] != src["diff"] or mech["ci95"] != src["ci95"]:
        problems.append("mechanism check differs")
    if data["verdict"]["primary"] != analysis["verdict_primary"] or data["verdict"]["top1"] != analysis["verdict_top1"]:
        problems.append("verdicts differ")

    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['settings'])} settings, {len(data['comparisons'])} comparisons, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
