"""AMENDMENT-1 analyses: control C on code embeddings, refits of the controls inside resamples, chance baseline."""
import math

import numpy as np
from sklearn.linear_model import LogisticRegression, LogisticRegressionCV
from sklearn.model_selection import StratifiedGroupKFold, StratifiedKFold
from sklearn.preprocessing import StandardScaler

from control import _fit_predict as fit_predict_a
from control import crossfit_scores, design_matrix, recall_at_false_bounce_rate

CS = np.logspace(-4, 1, 11)
SEEDS = (1, 2, 3, 4, 5)
C_VARIANTS = ("C", "C_fixed_penalty", "C_embeddings_only")


def length_scores(tasks):
    return np.array([math.log1p(len(t["patch"])) for t in tasks])


def matrix_c(tasks, emb_patch, emb_ticket, variant):
    """Patch and ticket embeddings, plus control A's 7 features and repository columns unless embeddings only."""
    parts = [emb_patch, emb_ticket]
    if variant != "C_embeddings_only":
        parts.append(design_matrix(tasks, with_repo=True))
    return np.hstack(parts)


def fit_predict_c(x_train, y_train, x_test, tuned, seed):
    """Scaler over every column on the training fold; penalty chosen by inner 5-fold log loss when tuned."""
    with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
        scaler = StandardScaler().fit(x_train)
        z_train, z_test = scaler.transform(x_train), scaler.transform(x_test)
        if tuned:
            model = LogisticRegressionCV(Cs=CS, cv=StratifiedKFold(n_splits=5, shuffle=True, random_state=seed),
                                         scoring="neg_log_loss", max_iter=5000)
        else:
            model = LogisticRegression(C=1.0, max_iter=5000)
        prob = model.fit(z_train, y_train).predict_proba(z_test)[:, 1]
    if not np.all(np.isfinite(prob)):
        raise FloatingPointError("control C produced non-finite scores")
    return prob


def crossfit_c(tasks, emb_patch, emb_ticket, truth, variant="C", seeds=SEEDS, folds=5):
    """Out-of-fold scores averaged over the same 5 stratified 5-fold splits as control A."""
    x = matrix_c(tasks, emb_patch, emb_ticket, variant)
    tuned = variant != "C_fixed_penalty"
    total = np.zeros(len(tasks))
    for seed in seeds:
        oof = np.zeros(len(tasks))
        for train, test in StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed).split(x, truth):
            oof[test] = fit_predict_c(x[train], truth[train], x[test], tuned, seed)
        total += oof
    return total / len(seeds)


def best_control_recall(truth, fbr, scores):
    return max(recall_at_false_bounce_rate(s, truth, fbr) for s in scores)


def gap_vs_best(bounce, truth, *scores):
    """Bouncer recall on incorrect patches minus the best control's recall at the bouncer's false-bounce rate."""
    if truth.sum() == 0 or truth.sum() == len(truth):
        return float("nan")
    fbr = bounce[truth == 0].mean()
    return float(bounce[truth == 1].mean() - best_control_recall(truth, fbr, scores))


def control_share_above_chance(bounce, truth, *scores):
    """(best control recall - chance) / (bouncer recall - chance); chance recall equals the false-bounce rate."""
    if truth.sum() == 0 or truth.sum() == len(truth):
        return float("nan")
    fbr = bounce[truth == 0].mean()
    lift = bounce[truth == 1].mean() - fbr
    if lift <= 0:
        return float("nan")
    return float((best_control_recall(truth, fbr, scores) - fbr) / lift)


def refit_scores(tasks, truth, emb_patch=None, emb_ticket=None, with_c=False):
    """Controls A, B and (optionally) C refit from scratch on the given tasks."""
    scores = [crossfit_scores(tasks), length_scores(tasks)]
    if with_c:
        scores.append(crossfit_c(tasks, emb_patch, emb_ticket, truth, "C"))
    return scores


def jackknife_interval(full, leave_outs, level=0.95):
    """Cluster jackknife: standard error from the leave-one-cluster-out values, t interval with G - 1 df."""
    from scipy import stats

    v = np.asarray(leave_outs, dtype=float)
    g = len(v)
    se = math.sqrt((g - 1) / g * float(np.sum((v - v.mean()) ** 2)))
    t = float(stats.t.ppf(0.5 + level / 2, g - 1))
    return {"estimate": full, "standard_error": se, "t_quantile": t, "interval": [full - t * se, full + t * se],
            "clusters": g, "leave_one_out_values": v.tolist()}


def crossfit_a_grouped(tasks, truth, groups, seeds=SEEDS, folds=5):
    """Control A refit on a resample: copies of one task always fall in the same fold."""
    x = design_matrix(tasks, with_repo=True)
    total = np.zeros(len(tasks))
    for seed in seeds:
        oof = np.zeros(len(tasks))
        for train, test in StratifiedGroupKFold(n_splits=folds, shuffle=True, random_state=seed).split(
                x, truth, groups):
            oof[test] = fit_predict_a(x[train], truth[train], x[test])
        total += oof
    return total / len(seeds)


def refit_bootstrap_replicate(tasks, bounce, truth, cluster_groups, seed, index):
    """One repository-cluster resample with control A refit inside it; returns the gap against A and B."""
    rng = np.random.default_rng([seed, index])
    picks = rng.integers(0, len(cluster_groups), len(cluster_groups))
    idx = np.concatenate([cluster_groups[p] for p in picks])
    y = truth[idx]
    if y.sum() == 0 or y.sum() == len(y):
        return float("nan")
    sub = [tasks[i] for i in idx]
    try:
        s_a = crossfit_a_grouped(sub, y, idx)
    except ValueError:
        return float("nan")
    return gap_vs_best(bounce[idx], y, s_a, length_scores(sub))
