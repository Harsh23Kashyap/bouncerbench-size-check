import json
import os

import numpy as np
import pytest

import runguard


def _package(tmp_path, sealed_text="protocol v1"):
    (tmp_path / "results").mkdir()
    (tmp_path / "PROTOCOL.md").write_text(sealed_text)
    integrity = runguard.integrity
    integrity.seal(str(tmp_path), ["PROTOCOL.md"])
    return tmp_path


def test_refuses_without_seal(tmp_path):
    with pytest.raises(SystemExit, match="no seal"):
        runguard.start(str(tmp_path / "results" / "x"), package=str(tmp_path))


def test_refuses_when_sealed_file_changed(tmp_path):
    pkg = _package(tmp_path)
    (pkg / "PROTOCOL.md").write_text("protocol v2")
    with pytest.raises(SystemExit, match="sealed files changed"):
        runguard.start(str(pkg / "results" / "x"), package=str(pkg))


def test_refuses_to_overwrite_results(tmp_path):
    pkg = _package(tmp_path)
    (pkg / "results" / "extension").mkdir()
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        runguard.start(str(pkg / "results" / "extension"), package=str(pkg))


def test_write_json_never_replaces(tmp_path):
    path = tmp_path / "r.json"
    runguard.write_json(runguard.integrity, str(path), {"a": 1})
    with pytest.raises(FileExistsError):
        runguard.write_json(runguard.integrity, str(path), {"a": 2})
    assert json.loads(path.read_text()) == {"a": 1}


def test_extension_analysis_runs_on_synthetic_tasks(tmp_path, monkeypatch):
    import run_extension

    monkeypatch.setattr(run_extension, "RESAMPLES", 50)
    rng = np.random.default_rng(0)
    tasks = []
    for i in range(120):
        wrong = int(rng.random() < 0.6)
        lines = "\n".join("+x" for _ in range(1 + int(rng.integers(0, 20)) + 10 * wrong))
        tasks.append({"instance_id": f"t{i}", "repo": f"r{i % 4}", "incorrect": wrong,
                      "patch": f"diff --git a/f.py b/f.py\n@@ -1 +1 @@\n{lines}", "problem_statement": "a b c"})
    truth = np.array([t["incorrect"] for t in tasks])
    preds = {"codex": np.where(rng.random(120) < 0.8, truth, 1 - truth)}
    out, *_ = run_extension.analyse(tasks, preds, "synthetic", str(tmp_path / "p.jsonl"), runguard.integrity)
    row = out["bouncers"]["codex"]
    assert -1.0 <= row["gap_vs_best_control"] <= 1.0
    lo, hi = row["gap_cluster"]["interval"]
    assert lo <= hi
    assert row["verdict_cluster"] in {"bouncer above control", "control above bouncer", "tie within margin",
                                      "inconclusive"}
