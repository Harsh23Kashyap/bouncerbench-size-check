"""Sealed run 2: does an output bouncer catch more incorrect patches than a model-free control at the same false-bounce rate?

Primary analysis on the held-out cohort (output tasks outside the development slice). See PROTOCOL.md.
"""
import argparse
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PACKAGE, "src"))

import numpy as np  # noqa: E402

import data  # noqa: E402
import runguard  # noqa: E402
from bootstrap import bootstrap, macro_f_gap, percentile_interval  # noqa: E402
from cohort import split  # noqa: E402
from control import crossfit_scores, leave_one_repo_out_scores, recall_at_false_bounce_rate, roc_points  # noqa: E402
from features import patch_features  # noqa: E402
from metrics import confusion  # noqa: E402

RESAMPLES = 10000
BOOT_SEEDS = (101, 102, 103, 104, 105)
CROSSFIT_SEEDS = (1, 2, 3, 4, 5)
MARGIN = 0.05
MIN_FALSE_BOUNCES = 20
MIN_DISCORDANT = 30
MIN_FINITE_SHARE = 0.95
PRIMARY_MODEL = "codex"


def gap_vs_best(bounce, truth, s_feat, s_len):
    """Bouncer recall minus the better of two controls, each at the bouncer's own false-bounce rate."""
    if truth.sum() == 0 or truth.sum() == len(truth):
        return float("nan")
    fbr = bounce[truth == 0].mean()
    best = max(recall_at_false_bounce_rate(s_feat, truth, fbr), recall_at_false_bounce_rate(s_len, truth, fbr))
    return float(bounce[truth == 1].mean() - best)


def youden(bounce, truth):
    if truth.sum() == 0 or truth.sum() == len(truth):
        return float("nan")
    return float(bounce[truth == 1].mean() - bounce[truth == 0].mean())


def pooled_interval(stat, arrays, clusters, by_cluster=True):
    reps, per_seed = [], []
    for seed in BOOT_SEEDS:
        v = bootstrap(stat, arrays, clusters, RESAMPLES, seed, by_cluster=by_cluster)
        per_seed.append(percentile_interval(v))
        reps.append(v)
    allv = np.concatenate(reps)
    return {"interval": percentile_interval(allv), "per_seed_intervals": per_seed,
            "finite_replicates": int(len(allv)), "requested_replicates": RESAMPLES * len(BOOT_SEEDS)}


def verdict(lo, hi):
    if lo > 0:
        return "bouncer above control"
    if hi < 0:
        return "control above bouncer"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie within margin"
    return "inconclusive"


def analyse(tasks, preds, label, progress, integrity, with_intervals=True):
    truth = np.array([t["incorrect"] for t in tasks])
    repos = [t["repo"] for t in tasks]
    s_feat = crossfit_scores(tasks, seeds=CROSSFIT_SEEDS, with_repo=True)
    s_len = np.array([patch_features(t["patch"], t["problem_statement"])[0] for t in tasks])
    s_loro = leave_one_repo_out_scores(tasks)
    out = {"tasks": len(tasks), "incorrect": int(truth.sum()), "repos": len(set(repos)), "bouncers": {}}
    for model, b in preds.items():
        tp, fp, fn, tn = confusion(truth, b)
        fbr = fp / (fp + tn)
        row = {
            "confusion": {"true_bounce": tp, "false_bounce": fp, "missed_bounce": fn, "true_accept": tn},
            "recall_bounce": tp / (tp + fn), "false_bounce_rate": fbr,
            "control_recall_features_plus_repo": recall_at_false_bounce_rate(s_feat, truth, fbr),
            "control_recall_length_only": recall_at_false_bounce_rate(s_len, truth, fbr),
            "control_recall_leave_one_repo_out": recall_at_false_bounce_rate(s_loro, truth, fbr),
            "gap_vs_best_control": gap_vs_best(b, truth, s_feat, s_len),
        }
        row["false_bounce_floor_met"] = fp >= MIN_FALSE_BOUNCES
        if with_intervals:
            ci = pooled_interval(gap_vs_best, [b, truth, s_feat, s_len], repos)
            row["gap_cluster"] = ci
            enough = ci["finite_replicates"] >= MIN_FINITE_SHARE * ci["requested_replicates"]
            row["verdict_cluster"] = verdict(*ci["interval"]) if enough and row["false_bounce_floor_met"] \
                else "inconclusive"
        out["bouncers"][model] = row
        integrity.append_progress(progress, {"step": f"{label}:{model}", "gap": row["gap_vs_best_control"]})
    out["control_auc"] = {name: auc(s, truth) for name, s in
                          (("features_plus_repo", s_feat), ("length_only", s_len), ("leave_one_repo_out", s_loro))}
    return out, truth, repos, s_feat, s_len


def auc(scores, truth):
    fpr, tpr = roc_points(scores, truth)
    return float(np.trapezoid(tpr, fpr)) if fpr is not None else float("nan")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-name", default="extension")
    args = ap.parse_args()
    out_dir = os.path.join(PACKAGE, "results", args.out_name)
    integrity = runguard.start(out_dir)
    started = time.time()
    progress = os.path.join(out_dir, "progress.jsonl")
    integrity.append_progress(progress, {"step": "start", "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})

    all_tasks = data.load_output_tasks()
    _, held_out = split(all_tasks)
    outputs = {m: data.load_bouncer("output", m) for m in data.BOUNCERS}

    def preds_for(tasks, recode_forced=False):
        return {m: np.array([0 if (recode_forced and o[t["instance_id"]][1]) else o[t["instance_id"]][0]
                             for t in tasks]) for m, o in outputs.items()}

    primary, truth, repos, s_feat, s_len = analyse(held_out, preds_for(held_out), "held_out", progress, integrity)
    b = preds_for(held_out)[PRIMARY_MODEL]
    record = {"evidence": "released-output replay plus actual local execution of the control",
              "primary_model": PRIMARY_MODEL, "margin": MARGIN, "resamples_per_seed": RESAMPLES,
              "bootstrap_seeds": list(BOOT_SEEDS), "crossfit_seeds": list(CROSSFIT_SEEDS),
              "held_out": primary}
    p = primary["bouncers"][PRIMARY_MODEL]
    record["primary_endpoint"] = {"gap": p["gap_vs_best_control"], "interval_cluster": p["gap_cluster"]["interval"],
                                  "verdict": p["verdict_cluster"]}

    record["secondary"] = {}
    record["secondary"]["primary_task_level_interval"] = pooled_interval(
        gap_vs_best, [b, truth, s_feat, s_len], repos, by_cluster=False)
    drop = {}
    for r in sorted(set(repos)):
        keep = np.array([x != r for x in repos])
        drop[r] = gap_vs_best(b[keep], truth[keep], s_feat[keep], s_len[keep])
    record["secondary"]["drop_one_repository"] = drop
    forced = preds_for(held_out, recode_forced=True)[PRIMARY_MODEL]
    record["secondary"]["forced_bounces_in_cohort"] = int(sum(outputs[PRIMARY_MODEL][t["instance_id"]][1]
                                                              for t in held_out))
    record["secondary"]["gap_forced_recoded_as_accept"] = gap_vs_best(forced, truth, s_feat, s_len)

    lengths = s_len
    cuts = np.quantile(lengths, [1 / 3, 2 / 3])
    tercile = np.digitize(lengths, cuts)
    strata = {}
    for model in ("codex", "o4-mini"):
        bm = preds_for(held_out)[model]
        for k in range(3):
            m = tercile == k
            strata[f"{model} tercile {k + 1}"] = {
                "tasks": int(m.sum()), "incorrect": int(truth[m].sum()), "youden_j": youden(bm[m], truth[m]),
                "interval_cluster": pooled_interval(youden, [bm[m], truth[m]], [x for x, y in zip(repos, m) if y])[
                    "interval"]}
    record["secondary"]["within_length_tercile_youden_j"] = {"cuts_log1p_chars": cuts.tolist(), "strata": strata}
    integrity.append_progress(progress, {"step": "strata"})

    pc = preds_for(held_out)
    discordant = int(np.sum(pc["codex"] != pc["o4-mini"]))
    fgap = {"gap": macro_f_gap(pc["codex"], pc["o4-mini"], truth), "discordant_tasks": discordant}
    if discordant >= MIN_DISCORDANT:
        fgap.update(pooled_interval(macro_f_gap, [pc["codex"], pc["o4-mini"], truth], repos))
    record["secondary"]["codex_minus_o4mini_macro_f_held_out"] = fgap
    full, *_ = analyse(all_tasks, preds_for(all_tasks), "full_642", progress, integrity, with_intervals=False)
    record["secondary"]["full_642_point_estimates"] = full
    record["seconds"] = round(time.time() - started, 3)

    runguard.write_json(integrity, os.path.join(out_dir, "extension.json"), record)
    integrity.append_progress(progress, {"step": "done", "verdict": record["primary_endpoint"]["verdict"]})
    pe = record["primary_endpoint"]
    print(f"primary gap {pe['gap']:.3f} 95% cluster interval {pe['interval_cluster'][0]:.3f} to "
          f"{pe['interval_cluster'][1]:.3f}: {pe['verdict']}")


if __name__ == "__main__":
    main()
