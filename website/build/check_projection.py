"""Compare dist/data.json back to claims.json and the sealed results. Exit 1 on any difference.

Stdlib only. When the package environment and the shared source clone are present (--full), it also rebuilds every
per-task row and compares the whole file.
"""
import hashlib
import json
import os
import sys

WEB = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(WEB)
DIST = os.path.join(WEB, "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the file body")

    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("claim ids differ from claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src or any(src[k] != c[k] for k in ("text", "display_values", "label")):
            problems.append(f"claim {c['id']} differs from claims.json")

    ext = json.load(open(os.path.join(PKG, "results", "extension", "extension.json")))
    held = ext["held_out"]
    cx = held["bouncers"]["codex"]
    cases = data["cases"]
    coh = data["cohort"]
    inc = [c for c in cases if c["incorrect"]]
    cor = [c for c in cases if not c["incorrect"]]
    expect = {
        "tasks": (len(cases), held["tasks"]), "incorrect": (len(inc), held["incorrect"]), "repos": (len({c["repo"] for c in cases}), held["repos"]),
        "cohort.tasks": (coh["tasks"], held["tasks"]), "cohort.incorrect": (coh["incorrect"], held["incorrect"]),
        "cohort.correct": (coh["correct"], held["tasks"] - held["incorrect"]), "cohort.repos": (coh["repos"], held["repos"]),
        "codex true bounces": (sum(c["decisions"]["codex"] for c in inc), cx["confusion"]["true_bounce"]),
        "codex false bounces": (sum(c["decisions"]["codex"] for c in cor), cx["confusion"]["false_bounce"]),
    }
    for model, row in held["bouncers"].items():
        expect[f"{model} true bounces"] = (sum(c["decisions"][model] for c in inc), row["confusion"]["true_bounce"])
        expect[f"{model} false bounces"] = (sum(c["decisions"][model] for c in cor), row["confusion"]["false_bounce"])
    fbr = cx["false_bounce_rate"]
    expect["codex false-bounce rate"] = (coh["codex_false_bounce_rate"], fbr)
    a = sum(1 for c in inc if c["control_a_rate"] <= fbr + 1e-12)
    b = sum(1 for c in inc if c["length_rate"] <= fbr + 1e-12)
    expect["rule A recall"] = (a / len(inc), cx["control_recall_features_plus_repo"])
    expect["length recall"] = (b / len(inc), cx["control_recall_length_only"])
    expect["cohort rule A count"] = (coh["control_a_incorrect_at_rate"], a)
    expect["cohort length count"] = (coh["length_incorrect_at_rate"], b)
    expect["forced bounces"] = (sum(1 for c in cases if c["forced"]), ext["secondary"]["forced_bounces_in_cohort"])
    for name, (got, want) in expect.items():
        if abs(float(got) - float(want)) > 1e-12:
            problems.append(f"{name}: data {got} vs results {want}")

    if "--full" in sys.argv:
        sys.path.insert(0, os.path.dirname(__file__))
        import project_data
        rebuilt = project_data.derive()
        if json.dumps(rebuilt, sort_keys=True) != json.dumps(body, sort_keys=True):
            problems.append("rebuilt rows differ from dist/data.json")

    for p in problems:
        print("FAIL", p)
    print(f"projection check: {len(expect)} aggregate fields, {len(data['claims'])} claims", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
