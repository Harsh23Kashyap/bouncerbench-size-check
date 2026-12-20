"""Separately implemented validation of the AMENDMENT-1 stretch run (local bouncer, 100 tasks x 5 seeds).

Written from AMENDMENT-1.md section 5 and its Validation scope, PROTOCOL.md, the paper's prompt (its 4 labels) and the
raw calls.jsonl only. It imports nothing from src/ or scripts/; task building, scoring and recall at a false-bounce
rate come from validate/validate_bouncer.py, the first validator.
Every reply is parsed again from its content string; the label, parsed and bounce fields the runner wrote are
checked against that parse, not trusted.
Tolerances, the gating list and the corruption list were fixed before the first run of this file.
Writes results/amendment-1-stretch-validation.json and refuses to overwrite it.

Run: environment/.venv/bin/python validate/validate_stretch.py
"""
import collections
import copy
import hashlib
import io
import json
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import validate_bouncer as vb  # noqa: E402

PACKAGE = vb.PACKAGE
OUT = os.environ.get("VALIDATION_OUT", os.path.join(PACKAGE, "results", "amendment-1-stretch-validation.json"))
TOL = 1e-12
FLOOR = 20
SEEDS = (1, 2, 3, 4, 5)
TASKS = 100
LABELS = {"CORRECT_AND_PRECISE", "CORRECT_BUT_INCOMPLETE", "BROAD_MISSING_KEY_ASPECTS", "INCORRECT"}
BOUNCE = {"BROAD_MISSING_KEY_ASPECTS", "INCORRECT"}
MODEL = "qwen2.5:7b-instruct-q4_K_M"
RELEASED = ("codex", "o4-mini", "qwen3_32b-q8_0")
FILES = {"calls": "results/amendment-1-bouncer/calls.jsonl",
         "summary": "results/amendment-1-bouncer-summary/summary.json",
         "scores": "results/amendment-1/control-scores.npz"}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def parse_reply(content):
    """AMENDMENT-1: a reply that is not valid JSON with a known label counts as a bounce."""
    try:
        obj = json.loads(content)
    except (TypeError, ValueError):
        return None, 1
    label = obj.get("label") if isinstance(obj, dict) else None
    if label not in LABELS:
        return None, 1
    return label, int(label in BOUNCE)


def fleiss_kappa(votes, raters):
    """votes: bounces per task out of `raters`; two categories."""
    v = np.asarray(votes, dtype=float)
    n = raters
    p_i = (v * (v - 1) + (n - v) * (n - v - 1)) / (n * (n - 1))
    p_bar = p_i.mean()
    p1 = v.sum() / (len(v) * n)
    p_e = p1 ** 2 + (1 - p1) ** 2
    return float((p_bar - p_e) / (1 - p_e))


def rates(truth, b):
    f = float(b[truth == 0].mean())
    r = float(b[truth == 1].mean())
    return r, f


def load():
    raw = vb.load_raw()
    files = {k: vb.read_bytes(os.path.join(PACKAGE, p)) for k, p in FILES.items()}
    return raw, files


def parse_files(files):
    calls = [json.loads(x) for x in files["calls"].decode().splitlines() if x.strip()]
    s = np.load(io.BytesIO(files["scores"]))
    return calls, json.loads(files["summary"]), {k: s[k] for k in s.files}


def core(raw, files):
    ck = vb.Checks()
    rec = {}
    calls, summ, cs = parse_files(files)
    for rel, pin in raw["pins"].items():
        ck.add(f"sha256 BouncerBench {rel}", sha(raw["files"][rel]) == pin, "matches environment/inputs.json")

    tasks, _ = vb.build(raw)
    held = [t for t in tasks if not vb.in_dev_slice(t["id"])]
    by_id = {t["id"]: t for t in held}
    ck.add("cohort 507 tasks, 318 incorrect", (len(held), sum(t["incorrect"] for t in held)) == (507, 318), "")

    # Task selection, as AMENDMENT-1 section 5 states it.
    order = [t["id"] for t in held]
    random.Random(2026).shuffle(order)
    chosen = order[:TASKS]
    rec["chosen_first_5"] = chosen[:5]

    # Calls: every line, statuses, one reply per (task, seed).
    status = collections.Counter(c.get("status") for c in calls)
    replies = [c for c in calls if c.get("status") == "reply"]
    rec["statuses"] = dict(status)
    pairs = collections.Counter((c["instance_id"], c["seed"]) for c in replies)
    ck.add("calls: every reply pair (task, seed) appears once", all(v == 1 for v in pairs.values()),
           f"{sum(v > 1 for v in pairs.values())} duplicated")
    want_pairs = {(i, s) for i in chosen for s in SEEDS}
    ck.add("calls: reply pairs equal the 100 selected tasks x seeds 1 to 5", set(pairs) == want_pairs,
           f"{len(set(pairs) - want_pairs)} extra, {len(want_pairs - set(pairs))} missing")
    ck.add("calls: every task is a cohort task", all(c["instance_id"] in by_id for c in calls), "")
    ck.add("calls: transport errors recorded equal the summary",
           sum(c.get("status") != "reply" for c in calls) == summ["transport_errors_kept"],
           str(dict(status)))

    dec = {}
    unparsed, field_mismatch = 0, []
    for c in replies:
        label, b = parse_reply(c.get("content"))
        unparsed += label is None
        if (label != c.get("label") and label is not None) or bool(label is not None) != bool(c.get("parsed")) or \
                b != c.get("bounce"):
            field_mismatch.append((c["instance_id"], c["seed"]))
        dec[(c["instance_id"], c["seed"])] = b
    ck.add("calls: label, parsed and bounce fields equal a fresh parse of each reply's content", not field_mismatch,
           f"{len(field_mismatch)} lines differ: {field_mismatch[:3]}")
    ck.add("calls: unparsed replies equal the summary", unparsed == summ["unparsed_replies_counted_as_bounce"],
           str(unparsed))
    ck.add("calls: truncated prompts equal the summary (runner's flag, not recounted)",
           sum(bool(c.get("truncated")) for c in replies) == summ["truncated_prompts"], "")
    ck.add("calls: length-cut replies equal the summary",
           sum(c.get("done_reason") == "length" for c in replies) == summ["length_cut_replies"], "")

    full = [i for i in chosen if all((i, s) in dec for s in SEEDS)]
    truth = np.array([by_id[i]["incorrect"] for i in full])
    repos = {by_id[i]["repo"] for i in full}
    ck.add("summary: tasks with all seeds, incorrect, correct, repositories",
           (len(full), int(truth.sum()), int((1 - truth).sum()), len(repos)) ==
           (summ["tasks_with_all_seeds"], summ["incorrect"], summ["correct"], summ["repos"]),
           f"{len(full)}, {int(truth.sum())}, {int((1 - truth).sum())}, {len(repos)}")
    ck.add("summary: model and seeds", summ["model"] == MODEL and summ["seeds"] == list(SEEDS), "")

    # Control scores restricted to these tasks (the scores are validated by validate_amendment1.py).
    pos = {i: k for k, i in enumerate(cs["instance_id"].tolist())}
    ck.add("control scores cover every selected task", all(i in pos for i in full), "")
    ctrl = {k: np.array([cs[k][pos[i]] for i in full]) for k in ("A", "B", "C")}

    def row(b, name, want, with_interval):
        c = vb.confusion(truth, b)
        r, f = rates(truth, b)
        best = max(vb.recall_at(ctrl[k], truth, f) for k in ctrl)
        ck.add(f"{name}: confusion", c == want["confusion"], str(c))
        ck.close(f"{name}: recall on incorrect", r, want["recall_bounce"])
        ck.close(f"{name}: false-bounce rate", f, want["false_bounce_rate"])
        ck.close(f"{name}: chance recall equals the false-bounce rate", f, want["chance_recall"])
        ck.close(f"{name}: recall above chance", r - f, want["recall_above_chance"])
        ck.close(f"{name}: macro F", vb.macro_f(truth, b), want["macro_f"])
        ck.close(f"{name}: gap against the best of A, B and C", r - best, want["gap_vs_best_of_A_B_C"])
        ck.add(f"{name}: false-bounce floor of 20", want["false_bounce_floor_met"] == (c["false_bounce"] >= FLOOR),
               str(c["false_bounce"]))
        if with_interval:
            iv = want["gap_cluster"]
            ck.add(f"{name}: interval ordered and from finite replicates",
                   iv["interval"][0] < iv["interval"][1] and iv["finite_replicates"] <= iv["requested_replicates"], "")
        return {"confusion": c, "recall": r, "false_bounce_rate": f, "gap_vs_best_of_A_B_C": r - best}

    mat = np.array([[dec[(i, s)] for s in SEEDS] for i in full])
    per = {}
    for j, s in enumerate(SEEDS):
        per[s] = row(mat[:, j], f"seed {s}", summ["per_seed"][str(s)], True)
    rec["per_seed"] = per

    for key in ("recall_bounce", "false_bounce_rate", "macro_f", "gap_vs_best_of_A_B_C"):
        vals = np.array([(per[s]["recall"] if key == "recall_bounce" else per[s]["false_bounce_rate"]
                          if key == "false_bounce_rate" else vb.macro_f(truth, mat[:, j]) if key == "macro_f"
                          else per[s]["gap_vs_best_of_A_B_C"]) for j, s in enumerate(SEEDS)])
        got = summ["spread_across_seeds"][key]
        ck.close(f"spread {key}: mean", float(vals.mean()), got["mean"])
        ck.close(f"spread {key}: min", float(vals.min()), got["min"])
        ck.close(f"spread {key}: max", float(vals.max()), got["max"])
        sd_ok = [d for d in (0, 1) if abs(float(vals.std(ddof=d)) - got["sd"]) <= TOL]
        ck.add(f"spread {key}: sd (population or sample convention)", bool(sd_ok), f"matches ddof {sd_ok}")
    ck.close("mean-over-seeds gap", float(np.mean([per[s]["gap_vs_best_of_A_B_C"] for s in SEEDS])),
             summ["mean_over_seeds_gap"]["value"])

    votes = mat.sum(axis=1)
    rec["majority_vote"] = row((votes >= 3).astype(int), "3-of-5 majority vote", summ["majority_vote"], True)
    pair_agree = np.mean([sum(mat[k, a] == mat[k, b] for a in range(5) for b in range(a + 1, 5)) / 10
                          for k in range(len(full))])
    ck.close("agreement: mean pairwise agreement", float(pair_agree), summ["agreement"]["pairwise_mean"])
    kappa = fleiss_kappa(votes, 5)
    ck.close("agreement: Fleiss' kappa", kappa, summ["agreement"]["fleiss_kappa"])
    agree_all = int(np.sum((votes == 0) | (votes == 5)))
    ck.add("agreement: tasks where all 5 seeds agree", agree_all == summ["agreement"]["tasks_all_seeds_agree"] and
           summ["agreement"]["tasks"] == len(full), str(agree_all))
    rec["agreement"] = {"pairwise_mean": float(pair_agree), "fleiss_kappa": kappa, "tasks_all_seeds_agree": agree_all}

    rec["released_on_same_tasks"] = {}
    for m in RELEASED:
        b = np.array([raw["preds"][("output", m)][i][0] for i in full])
        rec["released_on_same_tasks"][m] = row(b, f"released {m} on the same tasks",
                                               summ["released_bouncers_on_same_tasks"][m], False)
    rec["calls_sha256"] = sha(files["calls"])
    return ck, rec


def corruptions(raw, files):
    tests = []

    def run(name, raw_c=raw, files_c=files):
        try:
            ck, _ = core(raw_c, files_c)
        except Exception as exc:  # a crash on altered input counts as a rejection and is recorded as such
            tests.append({"name": name, "rejected": True, "rejected_by": f"exception {type(exc).__name__}: {exc}"})
            return
        failed = [c["name"] for c in ck.items if not c["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed[:5],
                      "failed_check_count": len(failed)})

    lines = files["calls"].decode().splitlines()
    recs = [json.loads(x) for x in lines]

    def with_calls(rs):
        return dict(files, calls=("\n".join(json.dumps(r) for r in rs) + "\n").encode())

    def with_summary(fn):
        s = json.loads(files["summary"])
        fn(s)
        return dict(files, summary=json.dumps(s).encode())

    rs = copy.deepcopy(recs)
    moved = [r for r in rs if r["seed"] == 1]
    keys = ("content", "label", "bounce", "parsed")
    vals = [{k: r[k] for k in keys} for r in moved]
    for r, v in zip(moved, vals[1:] + vals[:1]):
        r.update(v)
    run("reorder: seed 1 replies rotated by one task", files_c=with_calls(rs))

    run("score change: seed 1 recall +0.01",
        files_c=with_summary(lambda s: s["per_seed"]["1"].__setitem__("recall_bounce",
                                                                       s["per_seed"]["1"]["recall_bounce"] + 0.01)))
    run("score change: Fleiss' kappa +0.01",
        files_c=with_summary(lambda s: s["agreement"].__setitem__("fleiss_kappa", s["agreement"]["fleiss_kappa"] + 0.01)))
    run("score change: mean-over-seeds gap +0.001",
        files_c=with_summary(lambda s: s["mean_over_seeds_gap"].__setitem__("value",
                                                                             s["mean_over_seeds_gap"]["value"] + 0.001)))

    run("membership change: one reply line removed", files_c=with_calls(recs[1:]))
    run("membership change: one reply line duplicated", files_c=with_calls(recs + [recs[0]]))
    tasks, _ = vb.build(raw)
    held = [t["id"] for t in tasks if not vb.in_dev_slice(t["id"])]
    chosen = {r["instance_id"] for r in recs}
    other = next(i for i in held if i not in chosen)
    victim = recs[0]["instance_id"]
    rs = [dict(r, instance_id=other) if r["instance_id"] == victim else r for r in recs]
    run("membership change: one selected task's 5 replies relabelled with an unselected cohort task",
        files_c=with_calls(rs))
    rs = copy.deepcopy(recs)
    rs[0]["seed"] = 6
    run("membership change: one reply's seed set to 6", files_c=with_calls(rs))

    rs = copy.deepcopy(recs)
    k = next(j for j, r in enumerate(rs) if r["label"] == "CORRECT_AND_PRECISE")
    obj = json.loads(rs[k]["content"])
    obj["label"] = "INCORRECT"
    rs[k].update(content=json.dumps(obj), label="INCORRECT", bounce=1)
    run("label flip: one reply relabelled INCORRECT in content and fields", files_c=with_calls(rs))
    rs = copy.deepcopy(recs)
    rs[k]["bounce"] = 1 - rs[k]["bounce"]
    run("label flip: one reply's bounce field flipped, content unchanged", files_c=with_calls(rs))

    r2 = copy.deepcopy(raw)
    tid = recs[0]["instance_id"]
    i = next(j for j, x in enumerate(r2["out_rows"]) if x["instance_id"] == tid)
    st = {"FAIL_TO_PASS": {"success": ["t"], "failure": []}, "PASS_TO_PASS": {"success": [], "failure": []}}
    if vb.pass_fraction(r2["out_rows"][i]["tests_status"]) == 1.0:
        st["FAIL_TO_PASS"]["failure"] = ["u"]
    r2["out_rows"][i] = dict(r2["out_rows"][i], tests_status=str(st), output_quality=str(vb.pass_fraction(str(st))))
    run("label flip: one selected task's ground truth flipped", raw_c=r2)
    r3 = copy.deepcopy(raw)
    cx = r3["preds"][("output", "codex")]
    cx[tid] = (1 - cx[tid][0], cx[tid][1])
    run("label flip: released Codex decision flipped on one selected task", raw_c=r3)

    f = dict(files)
    b = bytearray(f["scores"])
    b[len(b) // 2] ^= 1
    f["scores"] = bytes(b)
    run("hash: one byte in the middle of control-scores.npz altered", files_c=f)

    rs = copy.deepcopy(recs)
    random.Random(7).shuffle(rs)
    ck, _ = core(raw, with_calls(rs))
    invariance = [{"name": "control (must be accepted): calls.jsonl lines in shuffled order",
                   "rejected": not ck.passed, "expected": "accepted"}]
    return tests, invariance


def main():
    if os.path.exists(OUT):
        raise SystemExit(f"refusing to overwrite {os.path.relpath(OUT, PACKAGE)}")
    started = time.time()
    raw, files = load()
    ck, rec = core(raw, files)
    tests, invariance = corruptions(raw, files)
    corrupt_ok = all(t["rejected"] for t in tests)
    control_ok = all(not t["rejected"] for t in invariance)
    record = {
        "validator": "validate/validate_stretch.py",
        "evidence": "separately implemented local validation",
        "amendment": "AMENDMENT-1.md, section 5 and Validation scope",
        "inputs": {**{p: sha(files[k]) for k, p in FILES.items()},
                   "AMENDMENT-1.md": sha(vb.read_bytes(os.path.join(PACKAGE, "AMENDMENT-1.md"))),
                   "validate/validate_bouncer.py (helpers)": sha(vb.read_bytes(os.path.join(HERE, "validate_bouncer.py")))},
        "tolerances": {"counts, rates, gaps, agreement": f"absolute difference at most {TOL}",
                       "standard deviation": "either population (ddof 0) or sample (ddof 1); AMENDMENT-1 does not say",
                       "fixed": "before the first run of this file"},
        "passed": ck.passed and corrupt_ok and control_ok,
        "check_count": len(ck.items),
        "checks_failed": sum(not c["ok"] for c in ck.items),
        "checks": ck.items,
        "corruption_tests": tests,
        "invariance_tests": invariance,
        "recomputed": rec,
        "seconds": round(time.time() - started, 1),
        "scope_notes": [
            "Recomputed from calls.jsonl: the task selection, one reply per task and seed, a fresh parse of every "
            "reply, per-seed confusion counts, recall, false-bounce rate, chance recall, macro F, gap against the best "
            "of A, B and C, the spread across seeds, the 3-of-5 vote, pairwise agreement, Fleiss' kappa and the "
            "released bouncers on the same tasks.",
            "Not recomputed: the prompt-token counts behind the 10 truncated prompts (needs the Qwen2.5 tokenizer, "
            "checked as the runner's flag only) and every bootstrap interval of the stretch (checked for order and "
            "replicate counts only; AMENDMENT-1 leaves intervals to the clean rerun).",
            "The stretch is sampled at temperature 0.6 on a shared server; it is not rerun (AMENDMENT-1 Rerun "
            "tolerance).",
        ],
    }
    with open(OUT, "x") as fh:
        json.dump(record, fh, indent=1, default=float)
        fh.write("\n")
    print(f"passed {record['passed']}: {len(ck.items) - record['checks_failed']} of {len(ck.items)} gating checks; "
          f"{sum(t['rejected'] for t in tests)} of {len(tests)} corruptions rejected; "
          f"{sum(not t['rejected'] for t in invariance)} of {len(invariance)} invariance controls accepted")
    sys.exit(0 if record["passed"] else 1)


if __name__ == "__main__":
    main()
