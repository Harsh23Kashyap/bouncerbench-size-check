"""Check a case card exported from the site against the published data and claims.

Usage (from the package folder): python3 website/tools/check_export.py <case-card.json>
Exit 0 when the card's provenance matches, its case is a real cohort row and every copied field and call is unchanged.
"""
import json
import os
import sys

WEB = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(WEB)


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(WEB, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("no data.json found in website/dist or website/public")


def check(card, data):
    problems = []
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "case", "operating_point", "calls"):
        if key not in card:
            problems.append(f"missing field {key}")
    if problems:
        return problems
    if card["schema"] != 1:
        problems.append("schema is not 1")
    if card["package_version"] != data["package_version"]:
        problems.append("package_version differs from the site data")
    if card["data_sha256"] != data["data_sha256"]:
        problems.append("data_sha256 differs from the site data")
    known = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    bad = [c for c in card["claim_ids"] if c not in known]
    if bad or not card["claim_ids"]:
        problems.append(f"unknown or empty claim ids: {bad}")
    rows = {c["id"]: c for c in data["cases"]}
    for field in ("case", "compared_with"):
        row = card.get(field)
        if row is None and field == "compared_with":
            continue
        if not isinstance(row, dict) or row.get("id") not in rows:
            problems.append(f"{field} is not a cohort case")
        elif row != rows[row["id"]]:
            problems.append(f"{field} {row['id']} differs from the published row")
    if problems:
        return problems
    case = rows[card["case"]["id"]]
    fbr = data["cohort"]["codex_false_bounce_rate"]
    op = card["operating_point"]
    if op.get("codex_false_bounce_rate") != fbr or op.get("correct") != data["cohort"]["correct"] or op.get("codex_false_bounces") != round(fbr * data["cohort"]["correct"]):
        problems.append("operating point differs from the site data")
    want = {"codex": case["decisions"]["codex"] == 1, "size_rule_a_at_codex_rate": case["control_a_rate"] <= fbr + 1e-12,
            "length_alone_at_codex_rate": case["length_rate"] <= fbr + 1e-12}
    if card["calls"] != want:
        problems.append(f"calls {card['calls']} do not follow from the row {want}")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    try:
        card = json.load(open(sys.argv[1]))
    except (OSError, json.JSONDecodeError) as err:
        print("FAIL could not read the card:", err)
        sys.exit(1)
    problems = check(card, load_data())
    for p in problems:
        print("FAIL", p)
    if not problems:
        print(f"PASS case card {card['case']['id']} matches data {card['data_sha256'][:12]} and claims {', '.join(card['claim_ids'])}")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
