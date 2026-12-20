"""Repository-cluster and task-level bootstrap for statistics of the output-bouncing tasks."""
import numpy as np

from control import recall_at_false_bounce_rate
from metrics import confusion, macro_f


def recall_gap(bounce, truth, control_scores):
    """Bouncer recall on incorrect patches minus the control's recall at the bouncer's own false-bounce rate."""
    bounce = np.asarray(bounce)
    truth = np.asarray(truth)
    if truth.sum() == 0 or truth.sum() == len(truth):
        return float("nan")
    rb = bounce[truth == 1].mean()
    fbr = bounce[truth == 0].mean()
    return float(rb - recall_at_false_bounce_rate(control_scores, truth, fbr))


def macro_f_gap(bounce_a, bounce_b, truth):
    return macro_f(*confusion(truth, bounce_a)) - macro_f(*confusion(truth, bounce_b))


def cluster_indices(clusters):
    groups = {}
    for i, c in enumerate(clusters):
        groups.setdefault(c, []).append(i)
    return [np.array(v) for _, v in sorted(groups.items())]


def bootstrap(stat, arrays, clusters, n_resamples, seed, by_cluster=True):
    """Resample whole clusters (or single tasks) with replacement and return the finite replicate values."""
    rng = np.random.default_rng(seed)
    arrays = [np.asarray(a) for a in arrays]
    groups = cluster_indices(clusters)
    n = len(arrays[0])
    out = []
    for _ in range(n_resamples):
        if by_cluster:
            picks = rng.integers(0, len(groups), len(groups))
            idx = np.concatenate([groups[p] for p in picks])
        else:
            idx = rng.integers(0, n, n)
        value = stat(*[a[idx] for a in arrays])
        if np.isfinite(value):
            out.append(value)
    return np.array(out)


def percentile_interval(values, level=0.95):
    a = (1 - level) / 2
    return float(np.quantile(values, a)), float(np.quantile(values, 1 - a))
