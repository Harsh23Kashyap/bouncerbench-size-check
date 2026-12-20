import math

from sklearn.metrics import f1_score, recall_score

from metrics import confusion, false_bounce_rate, i_score, macro_f, o_score, pass_fraction, recall_bounce


def test_pass_fraction_counts_both_test_groups():
    status = repr({"FAIL_TO_PASS": {"success": ["a"], "failure": ["b"]},
                   "PASS_TO_PASS": {"success": ["c", "d"], "failure": []}})
    assert pass_fraction(status) == 0.75


def test_pass_fraction_refuses_code():
    try:
        pass_fraction("__import__('os').getcwd()")
    except ValueError:
        return
    raise AssertionError("a non-literal tests_status must be rejected")


def test_macro_f_and_recall_match_sklearn():
    truth = [1, 1, 1, 0, 0, 1, 0, 1, 0, 0]
    pred = [1, 0, 1, 0, 1, 1, 0, 0, 0, 0]
    cm = confusion(truth, pred)
    assert cm == (3, 1, 2, 4)
    assert math.isclose(macro_f(*cm), f1_score(truth, pred, average="macro"))
    assert math.isclose(recall_bounce(*cm), recall_score(truth, pred))
    assert math.isclose(false_bounce_rate(*cm), 0.2)


def test_scores_sign_conventions():
    assert o_score([0, 1], [0, 1], [1.0, 0.5]) == 0.75
    assert o_score([0, 1], [1, 0], [1.0, 0.5]) == -0.75
    assert math.isclose(i_score([3, 0], [1, 0]), (2 / 3) * (1.5 + 1.5) / 2)
