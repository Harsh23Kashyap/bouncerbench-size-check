"""Shared start-up checks for sealed runners: seal intact, inputs pinned, output directory new."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
TOOLKIT = os.path.normpath(os.path.join(PACKAGE, "..", "..", "toolkit"))
if TOOLKIT not in sys.path:
    sys.path.insert(0, TOOLKIT)

from prt import integrity  # noqa: E402

import data  # noqa: E402


def start(out_dir, package=PACKAGE):
    """Refuse to run unless the seal exists and matches, inputs match their pins, and out_dir does not exist yet."""
    seal = os.path.join(package, "results", "freeze.json")
    if not os.path.exists(seal):
        raise SystemExit("refusing to run: no seal at results/freeze.json")
    changed = integrity.check_seal(package)
    if changed:
        raise SystemExit("refusing to run: sealed files changed: " + "; ".join(changed))
    problems = data.verify_inputs()
    if problems:
        raise SystemExit("refusing to run: " + "; ".join(problems))
    if os.path.exists(out_dir):
        raise SystemExit(f"refusing to overwrite existing results: {os.path.relpath(out_dir, package)}")
    os.makedirs(out_dir)
    return integrity


def write_json(integrity, path, record):
    import json
    with integrity.open_new(path) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
