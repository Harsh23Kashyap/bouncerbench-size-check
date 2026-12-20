"""Discriminating-power check on the development slice only. Runs before the seal."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PACKAGE, "src"))

import numpy as np  # noqa: E402

import data  # noqa: E402
from bootstrap import bootstrap, macro_f_gap, recall_gap  # noqa: E402
from cohort import split  # noqa: E402
from control import crossfit_scores  # noqa: E402
from features import patch_features  # noqa: E402

OUT = os.path.join(PACKAGE, "results", "dev", "power-dev.json")
RESAMPLES = 2000


def main():
    problems = data.verify_inputs()
    if problems:
        sys.exit("input check failed: " + "; ".join(problems))
    dev, held_out = split(data.load_output_tasks())
    truth = np.array([t["incorrect"] for t in dev])
    repos = [t["repo"] for t in dev]
    controls = {
        "features_plus_repo": crossfit_scores(dev, with_repo=True),
        "patch_length_only": np.array([patch_features(t["patch"], t["problem_statement"])[0] for t in dev]),
    }
    preds = {}
    for model in ("codex", "o4-mini"):
        out = data.load_bouncer("output", model)
        preds[model] = np.array([out[t["instance_id"]][0] for t in dev])
    scale = math.sqrt(len(dev) / len(held_out))
    record = {"dev_tasks": len(dev), "dev_incorrect": int(truth.sum()), "dev_repos": len(set(repos)),
              "held_out_tasks": len(held_out), "held_out_incorrect": sum(t["incorrect"] for t in held_out),
              "held_out_repos": len({t["repo"] for t in held_out}), "resamples": RESAMPLES, "gaps": {}}
    for model, b in preds.items():
        for cname, s in controls.items():
            point = recall_gap(b, truth, s)
            task_sd = float(np.std(bootstrap(recall_gap, [b, truth, s], repos, RESAMPLES, 11, by_cluster=False)))
            clus_sd = float(np.std(bootstrap(recall_gap, [b, truth, s], repos, RESAMPLES, 12, by_cluster=True)))
            record["gaps"][f"{model} vs {cname}"] = {
                "dev_point": point, "dev_task_sd": task_sd, "dev_cluster_sd": clus_sd,
                "projected_held_out_half_width_task": 1.96 * task_sd * scale,
                "projected_held_out_half_width_cluster": 1.96 * clus_sd * scale,
            }
    fgap = macro_f_gap(preds["codex"], preds["o4-mini"], truth)
    fsd = float(np.std(bootstrap(macro_f_gap, [preds["codex"], preds["o4-mini"], truth], repos, RESAMPLES, 13,
                                 by_cluster=False)))
    record["codex_minus_o4mini_macro_f"] = {"dev_point": fgap, "dev_task_sd": fsd,
                                            "projected_held_out_half_width_task": 1.96 * fsd * scale}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
