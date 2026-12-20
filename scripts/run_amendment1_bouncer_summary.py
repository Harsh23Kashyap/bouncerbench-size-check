"""AMENDMENT-1 stretch summary: seed-to-seed spread of the local bouncer and its gap against controls A, B and C.

Uses every task with a reply for all 5 seeds; a task's decision for a seed is its first reply.
"""
import argparse
import itertools
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PACKAGE, "src"))
sys.path.insert(0, HERE)

import numpy as np  # noqa: E402

import amendguard  # noqa: E402
import amendment as am  # noqa: E402
import data  # noqa: E402
from bootstrap import bootstrap, percentile_interval  # noqa: E402
from metrics import confusion, macro_f  # noqa: E402
from run_amendment1_bouncer import SEEDS  # noqa: E402

RESAMPLES = 10000
SEED_BOOT = {s: 500 + s for s in SEEDS}
MEAN_BOOT = (601, 602, 603, 604, 605)
VOTE_BOOT = (611, 612, 613, 614, 615)
MIN_FALSE_BOUNCES = 20


def fleiss_kappa(decisions):
    """Fleiss' kappa for binary decisions, rows = tasks, columns = seeds."""
    d = np.asarray(decisions, dtype=float)
    n = d.shape[1]
    yes = d.sum(axis=1)
    p_task = (yes * (yes - 1) + (n - yes) * (n - yes - 1)) / (n * (n - 1))
    p_yes = yes.sum() / d.size
    pe = p_yes ** 2 + (1 - p_yes) ** 2
    return float((p_task.mean() - pe) / (1 - pe)) if pe < 1 else float("nan")


def row(b, y, s_a, s_b, s_c):
    tp, fp, fn, tn = confusion(y, b)
    fbr = fp / (fp + tn) if fp + tn else float("nan")
    rb = tp / (tp + fn) if tp + fn else float("nan")
    return {"confusion": {"true_bounce": tp, "false_bounce": fp, "missed_bounce": fn, "true_accept": tn},
            "recall_bounce": rb, "false_bounce_rate": fbr, "chance_recall": fbr, "recall_above_chance": rb - fbr,
            "macro_f": macro_f(tp, fp, fn, tn), "gap_vs_best_of_A_B_C": am.gap_vs_best(b, y, s_a, s_b, s_c),
            "false_bounce_floor_met": fp >= MIN_FALSE_BOUNCES}


def pooled(stat, arrays, clusters, seeds):
    reps = [bootstrap(stat, arrays, clusters, RESAMPLES, s) for s in seeds]
    allv = np.concatenate(reps)
    return {"interval": percentile_interval(allv) if len(allv) else [float("nan")] * 2,
            "finite_replicates": int(len(allv)), "requested_replicates": RESAMPLES * len(seeds)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--calls", default="amendment-1-bouncer")
    ap.add_argument("--out-name", default="amendment-1-bouncer-summary")
    args = ap.parse_args()
    out_dir = os.path.join(PACKAGE, "results", args.out_name)
    integrity = amendguard.start(out_dir)
    started = time.time()
    first = {}
    errors = 0
    with open(os.path.join(PACKAGE, "results", args.calls, "calls.jsonl")) as f:
        for line in f:
            rec = json.loads(line)
            if rec["status"] != "reply":
                errors += 1
                continue
            first.setdefault((rec["instance_id"], rec["seed"]), rec)
    z = np.load(os.path.join(PACKAGE, "results", "amendment-1", "control-scores.npz"), allow_pickle=False)
    ids = z["instance_id"].tolist()
    keep = [i for i, iid in enumerate(ids) if all((iid, s) in first for s in SEEDS)]
    y = z["truth"][keep]
    s_a, s_b, s_c = z["A"][keep], z["B"][keep], z["C"][keep]
    tasks = {t["instance_id"]: t for t in data.load_output_tasks()}
    repos = [tasks[ids[i]]["repo"] for i in keep]
    dec = np.array([[first[(ids[i], s)]["bounce"] for s in SEEDS] for i in keep])
    recs = [first[(ids[i], s)] for i in keep for s in SEEDS]

    out = {"evidence": "actual local execution", "model": "qwen2.5:7b-instruct-q4_K_M", "seeds": list(SEEDS),
           "tasks_with_all_seeds": len(keep), "incorrect": int(y.sum()), "correct": int(len(y) - y.sum()),
           "repos": len(set(repos)), "transport_errors_kept": errors,
           "unparsed_replies_counted_as_bounce": int(sum(not r["parsed"] for r in recs)),
           "truncated_prompts": int(sum(r["truncated"] for r in recs)),
           "length_cut_replies": int(sum(r.get("done_reason") == "length" for r in recs)), "per_seed": {}}
    for j, s in enumerate(SEEDS):
        r = row(dec[:, j], y, s_a, s_b, s_c)
        r["gap_cluster"] = pooled(am.gap_vs_best, [dec[:, j], y, s_a, s_b, s_c], repos, (SEED_BOOT[s],))
        out["per_seed"][str(s)] = r
    keys = ("recall_bounce", "false_bounce_rate", "macro_f", "gap_vs_best_of_A_B_C")
    out["spread_across_seeds"] = {k: {"mean": float(np.mean([out["per_seed"][str(s)][k] for s in SEEDS])),
                                      "sd": float(np.std([out["per_seed"][str(s)][k] for s in SEEDS], ddof=1)),
                                      "min": float(min(out["per_seed"][str(s)][k] for s in SEEDS)),
                                      "max": float(max(out["per_seed"][str(s)][k] for s in SEEDS))} for k in keys}

    def mean_gap(*arrays):
        *bs, yy, a, b, c = arrays
        return float(np.mean([am.gap_vs_best(x, yy, a, b, c) for x in bs]))

    cols = [dec[:, j] for j in range(len(SEEDS))]
    out["mean_over_seeds_gap"] = {"value": mean_gap(*cols, y, s_a, s_b, s_c),
                                  **pooled(mean_gap, [*cols, y, s_a, s_b, s_c], repos, MEAN_BOOT)}
    vote = (dec.sum(axis=1) >= 3).astype(int)
    out["majority_vote"] = row(vote, y, s_a, s_b, s_c)
    out["majority_vote"]["gap_cluster"] = pooled(am.gap_vs_best, [vote, y, s_a, s_b, s_c], repos, VOTE_BOOT)
    pairs = list(itertools.combinations(range(len(SEEDS)), 2))
    out["agreement"] = {"pairwise_mean": float(np.mean([np.mean(dec[:, a] == dec[:, b]) for a, b in pairs])),
                        "fleiss_kappa": fleiss_kappa(dec),
                        "tasks_all_seeds_agree": int(np.sum((dec.sum(axis=1) == 0) | (dec.sum(axis=1) == 5))),
                        "tasks": len(keep)}
    released = {m: data.load_bouncer("output", m) for m in ("codex", "o4-mini", "qwen3_32b-q8_0")}
    out["released_bouncers_on_same_tasks"] = {
        m: row(np.array([o[ids[i]][0] for i in keep]), y, s_a, s_b, s_c) for m, o in released.items()}
    out["seconds"] = round(time.time() - started, 3)
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(out, f, indent=1)
        f.write("\n")
    sp = out["spread_across_seeds"]
    print(f"{len(keep)} tasks x {len(SEEDS)} seeds: recall {sp['recall_bounce']['min']:.3f} to "
          f"{sp['recall_bounce']['max']:.3f}, false-bounce rate {sp['false_bounce_rate']['min']:.3f} to "
          f"{sp['false_bounce_rate']['max']:.3f}, kappa {out['agreement']['fleiss_kappa']:.3f}")


if __name__ == "__main__":
    main()
