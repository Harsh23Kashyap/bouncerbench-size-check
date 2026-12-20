import numpy as np

from control import recall_at_false_bounce_rate, roc_points


def test_perfect_separation_gives_full_recall_at_zero_rate():
    s = np.array([0.9, 0.8, 0.2, 0.1])
    y = np.array([1, 1, 0, 0])
    assert recall_at_false_bounce_rate(s, y, 0.0) == 1.0


def test_constant_scores_give_chance_line():
    s = np.zeros(10)
    y = np.array([1] * 5 + [0] * 5)
    assert np.isclose(recall_at_false_bounce_rate(s, y, 0.3), 0.3)


def test_interpolates_between_thresholds():
    s = np.array([4, 3, 2, 1])
    y = np.array([1, 0, 1, 0])
    fpr, tpr = roc_points(s, y)
    assert fpr.tolist() == [0.0, 0.0, 0.5, 0.5, 1.0]
    assert tpr.tolist() == [0.0, 0.5, 0.5, 1.0, 1.0]
    assert np.isclose(recall_at_false_bounce_rate(s, y, 0.25), 0.5)
    assert np.isclose(recall_at_false_bounce_rate(s, y, 0.5), 1.0)
    assert np.isclose(recall_at_false_bounce_rate(s, y, 0.75), 1.0)


def test_empty_class_is_nan():
    assert np.isnan(recall_at_false_bounce_rate([1, 2], [1, 1], 0.1))
