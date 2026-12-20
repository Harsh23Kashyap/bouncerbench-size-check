"""AMENDMENT-1 run 2: control C, the chance baseline and refit intervals on the evaluation cohort (507 tasks).

Reads the embeddings written by run_amendment1_embed.py. See AMENDMENT-1.md.
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PACKAGE, "src"))

import numpy as np  # noqa: E402

import amendguard  # noqa: E402
import amendment as am  # noqa: E402
import data  # noqa: E402
from bootstrap import bootstrap, cluster_indices, percentile_interval  # noqa: E402
from cohort import split  # noqa: E402
from control import recall_at_false_bounce_rate, roc_points  # noqa: E402
from metrics import confusion, macro_f  # noqa: E402

RESAMPLES = 10000
BOOT_SEEDS = (201, 202, 203, 204, 205)
SHARE_SEEDS = (211, 212, 213, 214, 215)
REFIT_RESAMPLES = 10000
REFIT_SEED = 301
WORKERS = 8
MARGIN = 0.05
MIN_FALSE_BOUNCES = 20
MIN_FINITE_SHARE = 0.95
PRIMARY_MODEL = "codex"
EMBED_RUN = "amendment-1-embeddings"
SEALED_RUN = os.path.join("results", "extension", "extension.json")
CONTROLS = ("A", "B", "C", "C_fixed_penalty", "C_embeddings_only")


def pooled_interval(stat, arrays, clusters, seeds=BOOT_SEEDS, by_cluster=True):
    reps, per_seed = [], []
    for seed in seeds:
        v = bootstrap(stat, arrays, clusters, RESAMPLES, seed, by_cluster=by_cluster)
        per_seed.append(percentile_interval(v))
        reps.append(v)
    allv = np.concatenate(reps)
    return {"interval": percentile_interval(allv), "per_seed_intervals": per_seed,
            "finite_replicates": int(len(allv)), "requested_replicates": RESAMPLES * len(seeds)}


def verdict(lo, hi):
    if lo > 0:
        return "bouncer above control"
    if hi < 0:
        return "control above bouncer"
    if lo >= -MARGIN and hi <= MARGIN:
        return "tie within margin"
    return "inconclusive"


def auc(scores, truth):
    fpr, tpr = roc_points(scores, truth)
    return float(np.trapezoid(tpr, fpr)) if fpr is not None else float("nan")


def gap_abc(b, y, s_a, s_b, s_c):
    return am.gap_vs_best(b, y, s_a, s_b, s_c)


def gap_ab(b, y, s_a, s_b):
    return am.gap_vs_best(b, y, s_a, s_b)


def share_abc(b, y, s_a, s_b, s_c):
    return am.control_share_above_chance(b, y, s_a, s_b, s_c)


def load_embeddings(tasks):
    run = os.path.join(PACKAGE, "results", EMBED_RUN)
    with open(os.path.join(run, "meta.json")) as f:
        meta = json.load(f)
    path = os.path.join(run, "embeddings.npz")
    if amendguard.runguard.integrity.sha256_file(path) != meta["embeddings_sha256"]:
        raise SystemExit("refusing to run: embeddings.npz differs from the hash in its meta.json")
    z = np.load(path, allow_pickle=False)
    pos = {iid: i for i, iid in enumerate(z["instance_id"].tolist())}
    idx = [pos[t["instance_id"]] for t in tasks]
    return z["patch"][idx].astype(np.float64), z["ticket"][idx].astype(np.float64), meta["embeddings_sha256"]


def _limit_threads():
    from threadpoolctl import threadpool_limits
    threadpool_limits(1)


def _jackknife_worker(args):
    tasks, preds, truth, ep, et, repo = args
    keep = np.array([t["repo"] != repo for t in tasks])
    sub = [t for t, k in zip(tasks, keep) if k]
    y = truth[keep]
    s_a, s_b, s_c = am.refit_scores(sub, y, ep[keep], et[keep], with_c=True)
    out = {"tasks": int(keep.sum())}
    for m, b in preds.items():
        out[m] = {"gap_abc": gap_abc(b[keep], y, s_a, s_b, s_c), "gap_ab": gap_ab(b[keep], y, s_a, s_b)}
    return repo, out


def _refit_boot_worker(args):
    tasks, bounce, truth, groups, seed, indices = args
    return [am.refit_bootstrap_replicate(tasks, bounce, truth, groups, seed, i) for i in indices]


def bouncer_row(b, truth, scores):
    tp, fp, fn, tn = confusion(truth, b)
    fbr = fp / (fp + tn)
    rb = tp / (tp + fn)
    row = {"confusion": {"true_bounce": tp, "false_bounce": fp, "missed_bounce": fn, "true_accept": tn},
           "recall_bounce": rb, "false_bounce_rate": fbr, "chance_recall": fbr, "recall_above_chance": rb - fbr,
           "macro_f": macro_f(tp, fp, fn, tn), "false_bounce_floor_met": fp >= MIN_FALSE_BOUNCES,
           "control_recall": {}, "control_recall_above_chance": {}}
    for name in CONTROLS:
        r = recall_at_false_bounce_rate(scores[name], truth, fbr)
        row["control_recall"][name] = r
        row["control_recall_above_chance"][name] = r - fbr
    row["gap_vs_best_of_A_B"] = gap_ab(b, truth, scores["A"], scores["B"])
    row["gap_vs_best_of_A_B_C"] = gap_abc(b, truth, scores["A"], scores["B"], scores["C"])
    row["gap_vs_best_of_all_five"] = am.gap_vs_best(b, truth, *[scores[n] for n in CONTROLS])
    row["best_control_share_of_recall_above_chance_A_B_C"] = share_abc(b, truth, scores["A"], scores["B"],
                                                                       scores["C"])
    return row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-name", default="amendment-1")
    args = ap.parse_args()
    out_dir = os.path.join(PACKAGE, "results", args.out_name)
    integrity = amendguard.start(out_dir)
    started = time.time()
    progress = os.path.join(out_dir, "progress.jsonl")
    integrity.append_progress(progress, {"step": "start", "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})

    all_tasks = data.load_output_tasks()
    _, held = split(all_tasks)
    outputs = {m: data.load_bouncer("output", m) for m in data.BOUNCERS}
    preds = {m: np.array([o[t["instance_id"]][0] for t in held]) for m, o in outputs.items()}
    truth = np.array([t["incorrect"] for t in held])
    repos = [t["repo"] for t in held]
    ep, et, emb_sha = load_embeddings(held)

    scores = {"A": am.crossfit_scores(held), "B": am.length_scores(held)}
    integrity.append_progress(progress, {"step": "controls A and B"})
    for variant in am.C_VARIANTS:
        scores[variant] = am.crossfit_c(held, ep, et, truth, variant)
        integrity.append_progress(progress, {"step": f"control {variant}", "seconds": round(time.time() - started)})
    with integrity.open_new(os.path.join(out_dir, "control-scores.npz"), "xb") as f:
        np.savez(f, instance_id=np.array([t["instance_id"] for t in held]), truth=truth,
                 **{k: v for k, v in scores.items()})

    record = {"evidence": "released-output replay plus actual local execution of the controls",
              "amendment": "AMENDMENT-1.md", "embeddings_sha256": emb_sha, "primary_model": PRIMARY_MODEL,
              "margin": MARGIN, "resamples_per_seed": RESAMPLES, "bootstrap_seeds": list(BOOT_SEEDS),
              "cohort": {"tasks": len(held), "incorrect": int(truth.sum()), "repos": len(set(repos))},
              "control_auc": {n: auc(scores[n], truth) for n in CONTROLS}, "bouncers": {}}

    with open(os.path.join(PACKAGE, SEALED_RUN)) as f:
        sealed = json.load(f)["held_out"]
    diffs = []
    for m, b in preds.items():
        row = bouncer_row(b, truth, scores)
        record["bouncers"][m] = row
        s = sealed["bouncers"][m]
        diffs += [abs(row["control_recall"]["A"] - s["control_recall_features_plus_repo"]),
                  abs(row["control_recall"]["B"] - s["control_recall_length_only"]),
                  abs(row["gap_vs_best_of_A_B"] - s["gap_vs_best_control"])]
    diffs.append(abs(record["control_auc"]["A"] - sealed["control_auc"]["features_plus_repo"]))
    record["sealed_run_recomputed"] = {
        "compared": "control A and B recall at each bouncer's false-bounce rate, the sealed gap, control A AUC",
        "values_compared": len(diffs), "max_abs_difference": float(max(diffs)), "matched": bool(max(diffs) <= 1e-12),
        "codex_control_a_recall_x318": record["bouncers"]["codex"]["control_recall"]["A"] * int(truth.sum())}
    integrity.append_progress(progress, {"step": "point estimates", "sealed_matched":
                                         record["sealed_run_recomputed"]["matched"]})

    for m, b in preds.items():
        row = record["bouncers"][m]
        ci = pooled_interval(gap_abc, [b, truth, scores["A"], scores["B"], scores["C"]], repos)
        row["gap_vs_best_of_A_B_C_cluster"] = ci
        enough = ci["finite_replicates"] >= MIN_FINITE_SHARE * ci["requested_replicates"]
        row["verdict_cluster_A_B_C"] = verdict(*ci["interval"]) if enough and row["false_bounce_floor_met"] \
            else "inconclusive"
        integrity.append_progress(progress, {"step": f"cluster interval {m}", "interval": ci["interval"]})

    b = preds[PRIMARY_MODEL]
    p = record["bouncers"][PRIMARY_MODEL]
    record["amended_primary_endpoint"] = {
        "statistic": "Codex CLI recall on incorrect patches minus the best of controls A, B and C at its false-bounce "
                     "rate, evaluation cohort, control scores held fixed",
        "gap": p["gap_vs_best_of_A_B_C"], "interval_cluster": p["gap_vs_best_of_A_B_C_cluster"]["interval"],
        "verdict": p["verdict_cluster_A_B_C"], "target": "interval lower bound above 0",
        "target_met": bool(p["gap_vs_best_of_A_B_C_cluster"]["interval"][0] > 0)}

    sec = {}
    for m in (PRIMARY_MODEL, "o4-mini"):
        sec[f"{m}_best_control_share_above_chance"] = {
            "value": record["bouncers"][m]["best_control_share_of_recall_above_chance_A_B_C"],
            **pooled_interval(share_abc, [preds[m], truth, scores["A"], scores["B"], scores["C"]], repos,
                              seeds=SHARE_SEEDS)}
    sec["primary_task_level_interval"] = pooled_interval(
        gap_abc, [b, truth, scores["A"], scores["B"], scores["C"]], repos, by_cluster=False)
    integrity.append_progress(progress, {"step": "share and task-level intervals"})

    with ProcessPoolExecutor(WORKERS, initializer=_limit_threads) as ex:
        jobs = [(held, preds, truth, ep, et, r) for r in sorted(set(repos))]
        leave = dict(ex.map(_jackknife_worker, jobs))
    jack = {"refit": "controls A and C cross-fitted again without the dropped repository; B needs no fit",
            "drop_one_repository": leave}
    for m in (PRIMARY_MODEL, "o4-mini"):
        for key, full in (("gap_abc", record["bouncers"][m]["gap_vs_best_of_A_B_C"]),
                          ("gap_ab", record["bouncers"][m]["gap_vs_best_of_A_B"])):
            jack[f"{m}_{key}"] = am.jackknife_interval(full, [leave[r][m][key] for r in sorted(leave)])
    sec["refit_cluster_jackknife"] = jack
    integrity.append_progress(progress, {"step": "jackknife", "codex_gap_abc": jack["codex_gap_abc"]["interval"]})

    groups = cluster_indices(repos)
    chunks = np.array_split(np.arange(REFIT_RESAMPLES), WORKERS * 5)
    with ProcessPoolExecutor(WORKERS, initializer=_limit_threads) as ex:
        parts = ex.map(_refit_boot_worker, [(held, b, truth, groups, REFIT_SEED, c.tolist()) for c in chunks])
        values = np.array([v for part in parts for v in part])
    finite = values[np.isfinite(values)]
    sec["refit_cluster_bootstrap_codex_gap_ab"] = {
        "refit": "control A cross-fitted again inside every replicate (5 seeds, grouped folds keep copies of a task "
                 "together); the sealed statistic, best of controls A and B",
        "point": record["bouncers"][PRIMARY_MODEL]["gap_vs_best_of_A_B"], "interval": percentile_interval(finite),
        "finite_replicates": int(len(finite)), "requested_replicates": REFIT_RESAMPLES, "seed": REFIT_SEED,
        "sealed_conditional_interval": sealed["bouncers"][PRIMARY_MODEL]["gap_cluster"]["interval"]}
    integrity.append_progress(progress, {"step": "refit bootstrap",
                                         "interval": sec["refit_cluster_bootstrap_codex_gap_ab"]["interval"]})

    t_all = np.array([t["incorrect"] for t in all_tasks])
    ep_all, et_all, _ = load_embeddings(all_tasks)
    s_all = {"A": am.crossfit_scores(all_tasks), "B": am.length_scores(all_tasks)}
    for variant in am.C_VARIANTS:
        s_all[variant] = am.crossfit_c(all_tasks, ep_all, et_all, t_all, variant)
    full = {"tasks": len(all_tasks), "control_auc": {n: auc(s_all[n], t_all) for n in CONTROLS}, "bouncers": {}}
    for m, o in outputs.items():
        full["bouncers"][m] = bouncer_row(np.array([o[t["instance_id"]][0] for t in all_tasks]), t_all, s_all)
    sec["full_642_point_estimates"] = full
    record["secondary"] = sec
    record["seconds"] = round(time.time() - started, 3)

    runguard_write(integrity, os.path.join(out_dir, "amendment-1.json"), record)
    integrity.append_progress(progress, {"step": "done", "verdict": record["amended_primary_endpoint"]["verdict"]})
    pe = record["amended_primary_endpoint"]
    print(f"amended primary gap {pe['gap']:.3f} 95% cluster interval {pe['interval_cluster'][0]:.3f} to "
          f"{pe['interval_cluster'][1]:.3f}: {pe['verdict']}; sealed values matched: "
          f"{record['sealed_run_recomputed']['matched']}")


def runguard_write(integrity, path, record):
    with integrity.open_new(path) as f:
        json.dump(record, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
