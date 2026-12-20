"""Start-up checks for AMENDMENT-1 runners: both seals intact, inputs pinned, output directory new."""
import json
import os

import runguard

PACKAGE = runguard.PACKAGE
AMENDMENT_SEAL = os.path.join("results", "freeze-amendment-1.json")
AMENDMENT_INPUTS = os.path.join(PACKAGE, "environment", "amendment-1-inputs.json")


def check_files(pins, root):
    """Problems for every pinned file under root that is missing or differs from its sha256."""
    problems = []
    for rel, digest in pins.items():
        path = os.path.join(root, rel)
        if not os.path.exists(path):
            problems.append(f"missing: {path}")
        elif runguard.integrity.sha256_file(path) != digest:
            problems.append(f"hash mismatch: {path}")
    return problems


def amendment_inputs():
    with open(AMENDMENT_INPUTS) as f:
        return json.load(f)


def start(out_dir, package=PACKAGE, allow_existing=False):
    """Refuse to run unless the protocol seal and the amendment seal match, and out_dir is new.

    allow_existing is only for a resumed bouncer run, which appends missing calls and never rewrites a line.
    """
    integrity = runguard.integrity
    for seal in (os.path.join("results", "freeze.json"), AMENDMENT_SEAL):
        if not os.path.exists(os.path.join(package, seal)):
            raise SystemExit(f"refusing to run: no seal at {seal}")
        changed = integrity.check_seal(package, seal)
        if changed:
            raise SystemExit(f"refusing to run: files sealed in {seal} changed: " + "; ".join(changed))
    problems = runguard.data.verify_inputs()
    if problems:
        raise SystemExit("refusing to run: " + "; ".join(problems))
    if os.path.exists(out_dir) and not allow_existing:
        raise SystemExit(f"refusing to overwrite existing results: {os.path.relpath(out_dir, package)}")
    os.makedirs(out_dir, exist_ok=allow_existing)
    return integrity
