"""Check an exported comparison record against the site's data.json. Usage: python3 website/tools/check_export.py <record.json>. Exit 0 only if every value matches."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA_CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def zigzag():
    cells = sorted(((r, c) for r in range(8) for c in range(8)), key=lambda rc: (rc[0] + rc[1], rc[0] if (rc[0] + rc[1]) % 2 else rc[1]))
    return [r * 8 + c for r, c in cells]


def check(record, data):
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    for key, want in (("schema", 1), ("kind", "jpeg-table-comparison"), ("package_version", data["package_version"]), ("data_sha256", data["data_sha256"])):
        if record.get(key) != want:
            problems.append(f"{key} is {record.get(key)!r}, expected {want!r}")
    settings = {s["id"]: s for s in data["settings"]}
    order = zigzag()
    needed = set()
    for side in ("selected", "compare"):
        rec = record.get(side) or {}
        src = settings.get(rec.get("id"))
        if not src:
            problems.append(f"{side}: unknown table {rec.get('id')!r}")
            continue
        for k in ("label", "table", "top1_count", "n", "cr_aggregate", "shown"):
            if rec.get(k) != src[k]:
                problems.append(f"{side} {src['id']}: {k} differs from data.json")
        if rec.get("table_zigzag") != [src["table"][p] for p in order]:
            problems.append(f"{side} {src['id']}: table_zigzag is not the table read in zig-zag order")
        needed |= set(src["claims"])
    sel, cmp_id = (record.get("selected") or {}).get("id"), (record.get("compare") or {}).get("id")
    if sel == cmp_id:
        problems.append("selected and compare are the same table")
    pair = next((c for c in data["comparisons"] if {c["a"], c["b"]} == {sel, cmp_id}), None)
    if pair:
        needed |= set(pair["claims"])
        if record.get("comparison") != {"a": pair["a"], "b": pair["b"], "shown": pair["shown"]}:
            problems.append("comparison differs from the registered test in data.json")
    elif record.get("comparison") is not None:
        problems.append("comparison given for a pair with no registered test")
    mech = data["mechanism"]
    is_mech = (sel == mech["a"] and cmp_id in mech["against"]) or (cmp_id == mech["a"] and sel in mech["against"])
    if is_mech:
        needed |= set(mech["claims"])
        if record.get("mechanism") != {"a": mech["a"], "against": mech["against"], "shown": mech["shown"]}:
            problems.append("mechanism check differs from data.json")
    elif record.get("mechanism") is not None:
        problems.append("mechanism check given for a pair it does not cover")
    known = {c["id"] for c in data["claims"]}
    ids = record.get("claim_ids") or []
    if not set(ids) <= known:
        problems.append(f"unknown claim ids {sorted(set(ids) - known)}")
    if set(ids) != needed:
        problems.append(f"claim_ids {sorted(ids)} should be {sorted(needed)}")
    if not record.get("exported_at"):
        problems.append("exported_at missing")
    return problems


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    data_path = next((p for p in DATA_CANDIDATES if os.path.exists(p)), None)
    if not data_path:
        print("FAIL no data.json found; run npm run build in website/")
        return 1
    try:
        record = json.load(open(sys.argv[1]))
    except (OSError, ValueError) as err:
        print(f"FAIL cannot read the record: {err}")
        return 1
    problems = check(record, json.load(open(data_path)))
    for p in problems:
        print("FAIL", p)
    if not problems:
        print(f"PASS {record['selected']['id']} against {record['compare']['id']}: tables, values, comparison and claim ids match {os.path.relpath(data_path, os.getcwd())}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
