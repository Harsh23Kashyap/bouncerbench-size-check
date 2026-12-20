import json
import math

import numpy as np
import pytest

import amendguard
import amendment as am
import local_bouncer as lb
import runguard


def _tasks(n=120, seed=0):
    rng = np.random.default_rng(seed)
    tasks = []
    for i in range(n):
        wrong = int(rng.random() < 0.6)
        lines = "\n".join("+x" for _ in range(1 + int(rng.integers(0, 20)) + 10 * wrong))
        tasks.append({"instance_id": f"t{i}", "repo": f"r{i % 4}", "incorrect": wrong,
                      "patch": f"diff --git a/f.py b/f.py\n@@ -1 +1 @@\n{lines}", "problem_statement": "a b c"})
    return tasks, np.array([t["incorrect"] for t in tasks])


def test_share_above_chance_and_best_control():
    truth = np.array([1] * 10 + [0] * 10)
    bounce = np.array([1] * 6 + [0] * 4 + [1] * 2 + [0] * 8)
    weak = np.r_[np.linspace(1, 0, 10), np.linspace(1, 0, 10)]
    strong = np.r_[np.ones(10), np.zeros(10)]
    assert am.gap_vs_best(bounce, truth, weak, strong) == pytest.approx(0.6 - 1.0)
    share = am.control_share_above_chance(bounce, truth, weak)
    assert share == pytest.approx((0.2 - 0.2) / (0.6 - 0.2))


def test_jackknife_matches_hand_formula():
    vals = [0.2, 0.3, 0.25, 0.35]
    out = am.jackknife_interval(0.28, vals)
    v = np.array(vals)
    se = math.sqrt(3 / 4 * np.sum((v - v.mean()) ** 2))
    assert out["standard_error"] == pytest.approx(se)
    assert out["interval"][0] < 0.28 < out["interval"][1]


def test_control_c_scores_are_out_of_fold_probabilities():
    tasks, truth = _tasks()
    rng = np.random.default_rng(1)
    ep, et = rng.normal(size=(len(tasks), 16)), rng.normal(size=(len(tasks), 16))
    for variant in am.C_VARIANTS:
        s = am.crossfit_c(tasks, ep, et, truth, variant, seeds=(1,))
        assert s.shape == (len(tasks),) and np.all((s >= 0) & (s <= 1))


def test_refit_bootstrap_replicate_is_reproducible():
    tasks, truth = _tasks()
    bounce = truth.copy()
    groups = [np.arange(i, len(tasks), 4) for i in range(4)]
    a = am.refit_bootstrap_replicate(tasks, bounce, truth, groups, 301, 7)
    b = am.refit_bootstrap_replicate(tasks, bounce, truth, groups, 301, 7)
    assert a == b and math.isfinite(a)


def _fake_repo(tmp_path):
    (tmp_path / "prompts").mkdir()
    (tmp_path / "prompts" / "output_bouncer.txt").write_text("  system text  \n")
    (tmp_path / "4_simple_bouncer_experiment.py").write_text(
        "from typing import Literal\n"
        "class OutputBouncerResponse(BaseModel):\n"
        "    explanation: str = Field(description='why')\n"
        "    label: Literal['GOOD', 'INCORRECT']\n"
        "def output_bouncer(a, b):\n"
        "    user_prompt = dedent(\n        '''\n        P {generated_response}\n        I {issue_description}\n        '''\n"
        "    ).format(issue_description=b, generated_response=a)\n")
    return tmp_path


def test_prompt_parts_read_from_runner(tmp_path):
    system, template, schema = lb.paper_prompt_parts(str(_fake_repo(tmp_path)))
    assert system == "system text"
    assert template.format(issue_description="x", generated_response="y") == "\nP y\nI x\n"
    assert schema["properties"]["label"]["enum"] == ["GOOD", "INCORRECT"]
    assert schema["properties"]["explanation"]["description"] == "why"


def test_parse_label():
    labels = ["GOOD", "INCORRECT"]
    assert lb.parse_label(json.dumps({"explanation": "e", "label": "INCORRECT"}), labels) == "INCORRECT"
    assert lb.parse_label("{not json", labels) is None
    assert lb.parse_label(json.dumps({"label": "MAYBE"}), labels) is None
    assert lb.parse_label("[]", labels) is None


def test_fleiss_kappa():
    from run_amendment1_bouncer_summary import fleiss_kappa

    assert fleiss_kappa([[1, 1, 1], [0, 0, 0], [1, 1, 1]]) == pytest.approx(1.0)
    assert fleiss_kappa([[1, 0], [0, 1], [1, 0], [0, 1]]) == pytest.approx(-1.0)


def _package(tmp_path):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text("protocol")
    (tmp_path / "AMENDMENT-1.md").write_text("amendment")
    runguard.integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    return tmp_path


def test_amendment_guard(tmp_path, monkeypatch):
    pkg = _package(tmp_path)
    monkeypatch.setattr(runguard.data, "verify_inputs", lambda: [])
    with pytest.raises(SystemExit, match="no seal"):
        amendguard.start(str(pkg / "results" / "x"), package=str(pkg))
    runguard.integrity.seal(str(pkg), ["AMENDMENT-1.md"], out=amendguard.AMENDMENT_SEAL, label="amendment-1")
    amendguard.start(str(pkg / "results" / "x"), package=str(pkg))
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        amendguard.start(str(pkg / "results" / "x"), package=str(pkg))
    amendguard.start(str(pkg / "results" / "x"), package=str(pkg), allow_existing=True)
    (pkg / "AMENDMENT-1.md").write_text("changed")
    with pytest.raises(SystemExit, match="changed"):
        amendguard.start(str(pkg / "results" / "y"), package=str(pkg))
