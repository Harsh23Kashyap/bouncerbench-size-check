"""Sealed run 1: re-score every released bouncer output and compare with Tables II and III cell by cell."""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PACKAGE, "src"))

import data  # noqa: E402
import runguard  # noqa: E402
from metrics import i_score, o_score, summary  # noqa: E402
from reported import COUNTS, TABLE_II_INPUT, TABLE_III_OUTPUT  # noqa: E402


def rescore(task_name, tasks, truth_key):
    rows = {}
    for model in data.BOUNCERS:
        out = data.load_bouncer(task_name, model)
        kept = [t for t in tasks if t["instance_id"] in out]
        truth = [t[truth_key] for t in kept]
        pred = [out[t["instance_id"]][0] for t in kept]
        row = summary(truth, pred)
        row["forced_bounces"] = sum(out[t["instance_id"]][1] for t in kept)
        if task_name == "output":
            row["score"] = o_score(truth, pred, [t["pass_fraction"] for t in kept])
        else:
            row["score"] = i_score([t["level"] for t in kept], pred)
        rows[model] = row
    return rows


def compare(rows, table):
    cells = []
    for model, (fm, score, rb, fnr) in table.items():
        r = rows[model]
        ours = (round(r["macro_f"], 3), round(r["score"], 3), round(100 * r["recall_bounce"], 1),
                round(100 * r["false_bounce_rate"], 1))
        for name, rep, got in zip(("macro_f", "score", "R_b", "FNR_a"), (fm, score, rb, fnr), ours):
            cells.append({"model": model, "metric": name, "reported": rep, "ours": got, "match": rep == got})
    return cells


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-name", default="reproduction")
    args = ap.parse_args()
    out_dir = os.path.join(PACKAGE, "results", args.out_name)
    integrity = runguard.start(out_dir)
    started = time.time()
    progress = os.path.join(out_dir, "progress.jsonl")
    integrity.append_progress(progress, {"step": "start", "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})
    out_tasks = data.load_output_tasks()
    in_tasks = data.load_input_tasks()
    out_rows = rescore("output", out_tasks, "incorrect")
    in_rows = rescore("input", in_tasks, "vague")
    integrity.append_progress(progress, {"step": "rescored", "models": len(data.BOUNCERS)})
    counts = {"output_tasks": len(out_tasks), "output_incorrect": sum(t["incorrect"] for t in out_tasks),
              "input_tasks": len(in_tasks), "input_vague": sum(t["vague"] for t in in_tasks)}
    cells = compare(out_rows, TABLE_III_OUTPUT) + compare(in_rows, TABLE_II_INPUT)
    record = {
        "evidence": "released-output replay",
        "counts": counts, "counts_match": counts == COUNTS,
        "cells": cells, "cells_matched": sum(c["match"] for c in cells), "cells_total": len(cells),
        "all_match": counts == COUNTS and all(c["match"] for c in cells),
        "output": out_rows, "input": in_rows,
        "seconds": round(time.time() - started, 3),
    }
    runguard.write_json(integrity, os.path.join(out_dir, "reproduction.json"), record)
    integrity.append_progress(progress, {"step": "done", "all_match": record["all_match"]})
    print(f"cells matched {record['cells_matched']}/{record['cells_total']}; counts match {record['counts_match']}")
    sys.exit(0 if record["all_match"] else 1)


if __name__ == "__main__":
    main()
