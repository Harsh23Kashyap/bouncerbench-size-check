"""Model-free control bouncers and recall at a matched false-bounce rate."""
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from sklearn.preprocessing import StandardScaler

from features import patch_features


def design_matrix(tasks, with_repo, repos=None):
    x = np.array([patch_features(t["patch"], t["problem_statement"]) for t in tasks])
    if with_repo:
        repos = repos or sorted({t["repo"] for t in tasks})
        onehot = np.array([[1.0 if t["repo"] == r else 0.0 for r in repos] for t in tasks])
        x = np.hstack([x, onehot])
    return x


def _fit_predict(x_train, y_train, x_test):
    # numpy 2.2 with Apple Accelerate raises spurious matmul warnings; a finiteness check replaces them.
    with np.errstate(divide="ignore", over="ignore", invalid="ignore"):
        scaler = StandardScaler().fit(x_train)
        model = LogisticRegression(C=1.0, max_iter=2000).fit(scaler.transform(x_train), y_train)
        prob = model.predict_proba(scaler.transform(x_test))[:, 1]
    if not np.all(np.isfinite(prob)):
        raise FloatingPointError("control produced non-finite scores")
    return prob


def crossfit_scores(tasks, seeds=(1, 2, 3, 4, 5), folds=5, with_repo=True):
    """Out-of-fold probability of 'incorrect', averaged over repeated stratified K-fold splits.

    No task's own label enters its score; repeating the split with several seeds removes most fold-assignment noise.
    """
    x = design_matrix(tasks, with_repo)
    y = np.array([t["incorrect"] for t in tasks])
    total = np.zeros(len(tasks))
    for seed in seeds:
        oof = np.zeros(len(tasks))
        for train, test in StratifiedKFold(n_splits=folds, shuffle=True, random_state=seed).split(x, y):
            oof[test] = _fit_predict(x[train], y[train], x[test])
        total += oof
    return total / len(seeds)


def leave_one_repo_out_scores(tasks):
    """Stricter control: each repository is scored by a model fit on the other repositories, with no repo indicator."""
    x = design_matrix(tasks, with_repo=False)
    y = np.array([t["incorrect"] for t in tasks])
    repos = np.array([t["repo"] for t in tasks])
    scores = np.zeros(len(tasks))
    for r in sorted(set(repos)):
        test = repos == r
        if len(set(y[~test])) < 2:
            scores[test] = y[~test].mean()
            continue
        scores[test] = _fit_predict(x[~test], y[~test], x[test])
    return scores


def recall_at_false_bounce_rate(scores, truth, rate):
    """Recall on incorrect patches of the score-threshold rule whose false-bounce rate equals `rate`.

    Points between two thresholds are reached by randomising between them, so the ROC curve is interpolated linearly.
    """
    fpr, tpr = roc_points(scores, truth)
    if fpr is None:
        return float("nan")
    lo = np.searchsorted(fpr, rate, side="right") - 1
    if lo >= len(fpr) - 1:
        return float(tpr[-1])
    hi = lo + 1
    if fpr[hi] == fpr[lo]:
        return float(tpr[hi])
    w = (rate - fpr[lo]) / (fpr[hi] - fpr[lo])
    return float(tpr[lo] + w * (tpr[hi] - tpr[lo]))


def roc_points(scores, truth):
    """ROC vertices (one per distinct score, highest first) starting at (0, 0); None when a class is empty."""
    scores = np.asarray(scores, dtype=float)
    truth = np.asarray(truth, dtype=int)
    n_pos = int(truth.sum())
    n_neg = len(truth) - n_pos
    if n_pos == 0 or n_neg == 0:
        return None, None
    order = np.argsort(-scores, kind="mergesort")
    s, t = scores[order], truth[order]
    last_of_group = np.r_[s[1:] != s[:-1], True]
    tp = np.cumsum(t)[last_of_group]
    fp = np.cumsum(1 - t)[last_of_group]
    return np.r_[0.0, fp / n_neg], np.r_[0.0, tp / n_pos]
