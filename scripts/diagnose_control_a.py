"""Authored diagnostic: which parsing or scaling detail moves Codex control A recall between 98/318 and 94/318."""
import itertools
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

import data
from cohort import split
from control import recall_at_false_bounce_rate, crossfit_scores


def feats(patch, ticket, splitter, testflag):
    lines = patch.splitlines() if splitter == "splitlines" else patch.split("\n")
    added = removed = files = hunks = 0
    touches = 0
    for line in lines:
        if line.startswith("diff --git"):
            files += 1
            if testflag == "line-lower":
                touches |= "test" in line.lower()
            else:
                touches |= "test" in line.split(" b/", 1)[-1]
        elif line.startswith("@@"):
            hunks += 1
        elif line.startswith("+") and not line.startswith("+++"):
            added += 1
        elif line.startswith("-") and not line.startswith("---"):
            removed += 1
    return [math.log1p(len(patch)), math.log1p(added), math.log1p(removed), math.log1p(files), math.log1p(hunks),
            float(touches), math.log1p(len(ticket.split()))]


def control(tasks, y, splitter, testflag, scale, max_iter):
    x = np.array([feats(t["patch"], t["problem_statement"], splitter, testflag) for t in tasks])
    repos = sorted({t["repo"] for t in tasks})
    oh = np.array([[1.0 if t["repo"] == r else 0.0 for r in repos] for t in tasks])
    total = np.zeros(len(tasks))
    for seed in range(1, 6):
        oof = np.zeros(len(tasks))
        xa = np.hstack([x, oh])
        for tr, te in StratifiedKFold(5, shuffle=True, random_state=seed).split(xa, y):
            with np.errstate(all="ignore"):
                if scale == "all-columns":
                    sc = StandardScaler().fit(xa[tr]); z = sc.transform(xa)
                else:
                    sc = StandardScaler().fit(x[tr]); z = np.hstack([sc.transform(x), oh])
                oof[te] = LogisticRegression(C=1.0, max_iter=max_iter).fit(z[tr], y[tr]).predict_proba(z[te])[:, 1]
        total += oof
    return total / 5


tasks = data.load_output_tasks()
_, held = split(tasks)
y = np.array([t["incorrect"] for t in held])
codex = data.load_bouncer("output", "codex")
b = np.array([codex[t["instance_id"]][0] for t in held])
fbr = b[y == 0].mean()
rb = b[y == 1].mean()
s_len = np.array([math.log1p(len(t["patch"])) for t in held])
len_recall = recall_at_false_bounce_rate(s_len, y, fbr)
sealed = crossfit_scores(held)
out = {"codex_false_bounce_rate": fbr, "codex_recall": rb, "control_b_recall": len_recall,
       "sealed_code_control_a_recall": recall_at_false_bounce_rate(sealed, y, fbr), "variants": []}
diff_flags = sum(feats(t["patch"], t["problem_statement"], "splitlines", "line-lower")[5] !=
                 feats(t["patch"], t["problem_statement"], "split-newline", "b-path-case")[5] for t in held)
diff_lines = sum(feats(t["patch"], t["problem_statement"], "splitlines", "line-lower")[:5] !=
                 feats(t["patch"], t["problem_statement"], "split-newline", "line-lower")[:5] for t in held)
out["tasks_where_test_flag_differs"] = int(diff_flags)
out["tasks_where_line_split_changes_a_count"] = int(diff_lines)
for splitter, testflag, scale, it in itertools.product(("splitlines", "split-newline"), ("line-lower", "b-path-case"),
                                                       ("all-columns", "features-only"), (2000, 1000)):
    s = control(held, y, splitter, testflag, scale, it)
    r = recall_at_false_bounce_rate(s, y, fbr)
    out["variants"].append({"split": splitter, "test_flag": testflag, "scaling": scale, "max_iter": it,
                            "control_a_recall": r, "recall_x318": r * 318,
                            "gap_vs_best_of_a_b": rb - max(r, len_recall)})
path = os.path.join(PKG, "results", "diagnostics", "control-a-scaling.json")
os.makedirs(os.path.dirname(path), exist_ok=True)
with open(path, "x") as f:
    json.dump(out, f, indent=1)
    f.write("\n")
print(path)
