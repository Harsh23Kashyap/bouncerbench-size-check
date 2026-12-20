"""Loads the released BouncerBench tasks and bouncer outputs from a local clone, checking pinned hashes first."""
import csv
import hashlib
import json
import os

from metrics import INPUT_BOUNCE_LABELS, OUTPUT_BOUNCE_LABELS, pass_fraction

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
PINS = os.path.join(PACKAGE, "environment", "inputs.json")
DEFAULT_REPO = os.path.normpath(os.path.join(PACKAGE, "..", "..", "cache", "src", "uw-swag-BouncerBench"))

BOUNCERS = ["claude-3.7-sonnet", "gpt-4.1", "gemma3_27b-it-q8_0", "o4-mini", "qwen3_32b-q8_0", "codex"]
FORCED_EXPLANATION = "ERROR: FAILED TO PROCESS"

csv.field_size_limit(10**9)


def repo_dir():
    return os.environ.get("BOUNCERBENCH_REPO", DEFAULT_REPO)


def _sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(1 << 20):
            h.update(block)
    return h.hexdigest()


def verify_inputs(root=None):
    """Return a list of problems; empty when every pinned input file matches its sha256."""
    root = root or repo_dir()
    with open(PINS) as f:
        pins = json.load(f)
    problems = []
    for rel, digest in pins["files"].items():
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            problems.append(f"missing input: {rel}")
        elif _sha256(path) != digest:
            problems.append(f"input hash mismatch: {rel}")
    return problems


def load_output_tasks(root=None):
    root = root or repo_dir()
    with open(os.path.join(root, "dataset", "random_sample_bouncer.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    tasks = []
    for r in rows:
        frac = pass_fraction(r["tests_status"])
        tasks.append({
            "instance_id": r["instance_id"], "repo": r["repo"], "agent": r["agent"],
            "patch": r["patch"], "problem_statement": r["problem_statement"],
            "pass_fraction": frac, "incorrect": int(frac < 1.0),
        })
    return tasks


def load_input_tasks(root=None):
    root = root or repo_dir()
    with open(os.path.join(root, "dataset", "input_bouncer.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    return [{"instance_id": r["instance_id"], "repo": r["repo"], "level": int(float(r["underspecified"])),
             "vague": int(float(r["underspecified"]) >= 2)} for r in rows]


def load_bouncer(task, model, root=None):
    """Map instance_id to (bounce 0/1, forced flag) for one released output file."""
    root = root or repo_dir()
    with open(os.path.join(root, "outputs", f"{task}_bouncer_{model}.json")) as f:
        data = json.load(f)
    labels = OUTPUT_BOUNCE_LABELS if task == "output" else INPUT_BOUNCE_LABELS
    return {iid: (int(v["label"] in labels), str(v.get("explanation", "")).strip() == FORCED_EXPLANATION)
            for iid, v in data.items()}
