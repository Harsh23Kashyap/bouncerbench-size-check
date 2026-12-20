"""Write public/data.json from the validated results and the released per-task labels.

Run with the package environment: ../environment/.venv/bin/python build/project_data.py
It stops if a validation did not pass, if any input hash changed, or if the per-task rows do not add up to the
sealed extension results (Codex 193 of 318 at 36 of 189, control A 98 of 318, length alone 88 of 318).
"""
import ast
import hashlib
import json
import os
import re
import sys

WEB = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(WEB)
OUT = os.path.join(WEB, "public", "data.json")
CACHE = os.path.normpath(os.path.join(PKG, "..", "..", "cache"))
CLONE = os.path.join(CACHE, "src", "uw-swag-BouncerBench")
PAPER_TEX = os.path.join(CACHE, "papers", "arxiv-2506.17812", "src", "main.tex")

sys.path.insert(0, os.path.join(PKG, "src"))

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
PHONE = re.compile(r"(?<![\w-])(?:\+\d{1,3}[ .-])?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}(?![\w-])")
BOUNCERS = {"codex": "Codex CLI", "o4-mini": "o4-mini", "claude-3.7-sonnet": "Claude 3.7 Sonnet",
            "gpt-4.1": "GPT-4.1", "gemma3_27b-it-q8_0": "Gemma3 27B", "qwen3_32b-q8_0": "Qwen3 32B"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def input_path(rel):
    if rel.startswith("BouncerBench@94c157d/"):
        return os.path.join(CLONE, rel.split("/", 1)[1])
    if rel.startswith("paper LaTeX main.tex"):
        return PAPER_TEX
    # labels such as "validate/validate_bouncer.py (helpers)" name a file and the part of it that was used
    return os.path.join(PKG, re.sub(r" \([^)]*\)$", "", rel))


def check_validations():
    names = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert names, "no validation results"
    for name in names:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(input_path(rel)) == digest, f"{rel} changed after {name}"
    rerun_path = os.path.join(PKG, "results", "rerun.json")
    rerun = json.load(open(rerun_path))
    if rerun["matched"] is not True:
        # The site reads only the reproduction and extension results. A non-match is accepted only when a
        # disposition reports on this exact rerun.json and every difference is the embedding runner's.
        disp = json.load(open(os.path.join(PKG, "results", "rerun-disposition.json")))
        assert disp["disposition"] == "non-match reported", "clean rerun did not match and has no disposition"
        assert disp["reports_on"]["sha256"] == sha256(rerun_path), "disposition is for another rerun.json"
        assert all("embed" in d["field"] for d in rerun["differences"]), "a non-embedding field differs"
        for run in rerun["runs"]:
            if run["script"] in ("run_reproduction.py", "run_extension.py"):
                assert run["returncode"] == 0, f"{run['script']} failed in the rerun"


def redact(text):
    """Patch-derived strings are agent output: mask e-mail addresses and phone numbers before publishing."""
    hits = len(EMAIL.findall(text)) + len(PHONE.findall(text))
    return PHONE.sub("[phone redacted]", EMAIL.sub("[email redacted]", text)), hits


def diffstat(patch):
    files, current = [], None
    for line in patch.splitlines():
        if line.startswith("diff --git"):
            m = re.match(r"diff --git a/(\S+) b/(\S+)", line)
            current = {"path": m.group(2) if m else line[11:], "added": 0, "removed": 0, "hunks": 0}
            files.append(current)
        elif current is None:
            continue
        elif line.startswith("@@"):
            current["hunks"] += 1
        elif line.startswith("+") and not line.startswith("+++"):
            current["added"] += 1
        elif line.startswith("-") and not line.startswith("---"):
            current["removed"] += 1
    return files


def tests(tests_status):
    s = ast.literal_eval(tests_status)
    return {"f2p_pass": len(s["FAIL_TO_PASS"]["success"]), "f2p_fail": len(s["FAIL_TO_PASS"]["failure"]),
            "p2p_pass": len(s["PASS_TO_PASS"]["success"]), "p2p_fail": len(s["PASS_TO_PASS"]["failure"])}


def entry_rates(scores, truth):
    """For each task, the false-bounce rate a score-threshold control must accept before it bounces that task."""
    neg = sorted((s for s, t in zip(scores, truth) if t == 0), reverse=True)
    n = len(neg)
    return [sum(1 for v in neg if v >= s) / n for s in scores]


def derive():
    import csv

    import numpy as np

    import data as pkgdata
    from cohort import split
    from control import crossfit_scores, roc_points
    from features import patch_features

    csv.field_size_limit(10**9)
    with open(os.path.join(CLONE, "dataset", "random_sample_bouncer.csv"), newline="") as f:
        raw = {r["instance_id"]: r for r in csv.DictReader(f)}
    _, held = split(pkgdata.load_output_tasks(CLONE))
    outputs = {m: pkgdata.load_bouncer("output", m, CLONE) for m in BOUNCERS}
    truth = [t["incorrect"] for t in held]
    s_feat = crossfit_scores(held, seeds=(1, 2, 3, 4, 5), with_repo=True)
    s_len = np.array([patch_features(t["patch"], t["problem_statement"])[0] for t in held])
    rate_feat = entry_rates(list(s_feat), truth)
    rate_len = entry_rates(list(s_len), truth)

    ext = json.load(open(os.path.join(PKG, "results", "extension", "extension.json")))
    cx = ext["held_out"]["bouncers"]["codex"]
    fbr = cx["false_bounce_rate"]
    redactions = 0
    rows = []
    for i, t in enumerate(held):
        r = raw[t["instance_id"]]
        files = diffstat(t["patch"])
        for fl in files:
            fl["path"], hits = redact(fl["path"])
            redactions += hits
        agent, hits = redact(t["agent"])
        redactions += hits
        owner_repo, number = t["instance_id"].rsplit("-", 1)
        feats = patch_features(t["patch"], t["problem_statement"])
        rows.append({
            "id": t["instance_id"], "repo": t["repo"], "agent": agent,
            "url": f"https://github.com/{t['repo']}/pull/{number}",
            "incorrect": t["incorrect"], "tests": tests(r["tests_status"]),
            "decisions": {m: outputs[m][t["instance_id"]][0] for m in BOUNCERS},
            "forced": outputs["codex"][t["instance_id"]][1],
            "chars": len(t["patch"]), "files": files, "touches_tests": int(feats[5]),
            "ticket_words": len(t["problem_statement"].split()),
            "log_chars": round(float(s_len[i]), 6),
            "control_a_score": round(float(s_feat[i]), 6),
            "control_a_rate": round(rate_feat[i], 6), "length_rate": round(rate_len[i], 6),
        })

    def count(key, rate, label):
        return sum(1 for row in rows if row["incorrect"] == label and row[key] <= rate + 1e-12)

    n_inc, n_cor = sum(truth), len(truth) - sum(truth)
    a_inc, b_inc = count("control_a_rate", fbr, 1), count("length_rate", fbr, 1)
    assert sum(r["decisions"]["codex"] for r in rows if r["incorrect"]) == cx["confusion"]["true_bounce"] == 193
    assert sum(r["decisions"]["codex"] for r in rows if not r["incorrect"]) == cx["confusion"]["false_bounce"] == 36
    assert count("control_a_rate", fbr, 0) == 36 and count("length_rate", fbr, 0) == 36, "control operating point"
    assert abs(a_inc / n_inc - cx["control_recall_features_plus_repo"]) < 1e-12, (a_inc, n_inc)
    assert abs(b_inc / n_inc - cx["control_recall_length_only"]) < 1e-12, (b_inc, n_inc)

    fpr, tpr = roc_points(s_feat, truth)
    lfpr, ltpr = roc_points(s_len, truth)
    curve = [[round(float(x), 5), round(float(y), 5)] for x, y in zip(fpr, tpr)]
    lcurve = [[round(float(x), 5), round(float(y), 5)] for x, y in zip(lfpr, ltpr)]
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    return {
        "schema": 1, "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "display_values", "label")} for c in claims],
        "cohort": {"tasks": len(rows), "incorrect": n_inc, "correct": n_cor, "repos": len({r["repo"] for r in rows}),
                   "codex_false_bounce_rate": fbr, "control_a_incorrect_at_rate": a_inc,
                   "length_incorrect_at_rate": b_inc, "redactions": redactions},
        "bouncers": BOUNCERS,
        "curves": {"control_a": curve, "length": lcurve},
        "cases": rows,
    }


def main():
    check_validations()
    data = derive()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, separators=(",", ":"))
    print("wrote public/data.json:", len(data["cases"]), "cases,", data["cohort"]["redactions"], "redactions")


if __name__ == "__main__":
    main()
