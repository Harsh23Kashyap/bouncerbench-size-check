"""Bouncer metrics written from the definitions in arXiv 2506.17812 Section III-D."""
import ast

OUTPUT_BOUNCE_LABELS = ("BROAD_MISSING_KEY_ASPECTS", "INCORRECT")
INPUT_BOUNCE_LABELS = ("VAGUE", "IMPOSSIBLE_TO_SOLVE")


def pass_fraction(tests_status):
    """Share of fail-to-pass plus pass-to-pass tests that pass; the field is a Python literal, never eval'd."""
    status = ast.literal_eval(tests_status)
    passed = len(status["FAIL_TO_PASS"]["success"]) + len(status["PASS_TO_PASS"]["success"])
    total = passed + len(status["FAIL_TO_PASS"]["failure"]) + len(status["PASS_TO_PASS"]["failure"])
    return passed / total if total else 0.0


def confusion(truth, pred):
    """Counts with 'bounce' as the positive class: (true bounce, false bounce, missed bounce, true accept)."""
    tp = fp = fn = tn = 0
    for t, p in zip(truth, pred):
        if t and p:
            tp += 1
        elif p:
            fp += 1
        elif t:
            fn += 1
        else:
            tn += 1
    return tp, fp, fn, tn


def _f1(tp, fp, fn):
    return 2 * tp / (2 * tp + fp + fn) if tp else 0.0


def macro_f(tp, fp, fn, tn):
    return (_f1(tp, fp, fn) + _f1(tn, fn, fp)) / 2


def recall_bounce(tp, fp, fn, tn):
    return tp / (tp + fn) if tp + fn else float("nan")


def false_bounce_rate(tp, fp, fn, tn):
    return fp / (fp + tn) if fp + tn else float("nan")


def i_score(levels, pred):
    """(2/3) * mean of (-1)^(1 - bounce) * (level - 1.5) over the 4-level specification label."""
    terms = [(1 if p else -1) * (lv - 1.5) for lv, p in zip(levels, pred)]
    return (2 / 3) * sum(terms) / len(terms)


def o_score(truth, pred, fractions):
    """Mean of (-1)^(bounce + incorrect) * pass fraction."""
    terms = [(1 if (int(p) + int(t)) % 2 == 0 else -1) * f for t, p, f in zip(truth, pred, fractions)]
    return sum(terms) / len(terms)


def summary(truth, pred):
    cm = confusion(truth, pred)
    return {
        "n": len(truth),
        "confusion": dict(zip(("true_bounce", "false_bounce", "missed_bounce", "true_accept"), cm)),
        "macro_f": macro_f(*cm),
        "recall_bounce": recall_bounce(*cm),
        "false_bounce_rate": false_bounce_rate(*cm),
    }
