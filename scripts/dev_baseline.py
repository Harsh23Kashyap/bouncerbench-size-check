"""Development-slice check of the reimplemented scorer against scikit-learn. Runs before the seal."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PACKAGE, "src"))

from sklearn.metrics import f1_score, recall_score  # noqa: E402

import data  # noqa: E402
from cohort import is_dev  # noqa: E402
from metrics import i_score, o_score, summary  # noqa: E402

OUT = os.path.join(PACKAGE, "results", "dev", "baseline-dev.json")


def check(task_name, tasks, truth_key):
    rows = {}
    worst = 0.0
    for model in data.BOUNCERS:
        out = data.load_bouncer(task_name, model)
        kept = [t for t in tasks if t["instance_id"] in out]
        truth = [t[truth_key] for t in kept]
        pred = [out[t["instance_id"]][0] for t in kept]
        ours = summary(truth, pred)
        sk_f = f1_score(truth, pred, average="macro")
        sk_r = recall_score(truth, pred)
        worst = max(worst, abs(ours["macro_f"] - sk_f), abs(ours["recall_bounce"] - sk_r))
        row = dict(ours, sklearn_macro_f=sk_f, sklearn_recall=sk_r,
                   forced=sum(out[t["instance_id"]][1] for t in kept))
        if task_name == "output":
            row["o_score"] = o_score(truth, pred, [t["pass_fraction"] for t in kept])
        else:
            row["i_score"] = i_score([t["level"] for t in kept], pred)
        rows[model] = row
    return rows, worst


def main():
    problems = data.verify_inputs()
    if problems:
        sys.exit("input check failed: " + "; ".join(problems))
    out_tasks = [t for t in data.load_output_tasks() if is_dev(t["instance_id"])]
    in_tasks = [t for t in data.load_input_tasks() if is_dev(t["instance_id"])]
    out_rows, out_worst = check("output", out_tasks, "incorrect")
    in_rows, in_worst = check("input", in_tasks, "vague")
    record = {
        "slice": "development (src/cohort.py rule)",
        "output_tasks": len(out_tasks), "output_incorrect": sum(t["incorrect"] for t in out_tasks),
        "input_tasks": len(in_tasks), "input_vague": sum(t["vague"] for t in in_tasks),
        "max_abs_diff_vs_sklearn": max(out_worst, in_worst),
        "within_tolerance": max(out_worst, in_worst) < 1e-12,
        "output": out_rows, "input": in_rows,
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({k: v for k, v in record.items() if k not in ("output", "input")}))
    for task_name in ("output", "input"):
        for m, r in record[task_name].items():
            print(task_name, m, r["n"], round(r["macro_f"], 3), round(100 * r["recall_bounce"], 1),
                  round(100 * r["false_bounce_rate"], 1), r["forced"])


if __name__ == "__main__":
    main()
