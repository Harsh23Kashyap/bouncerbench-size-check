"""Clean rerun of both sealed runners from a fresh environment, compared field by field with the sealed outputs.

Run through prt heavy. The fresh environment is rerun-env/.venv, built with `UV_NO_CACHE=1 uv sync --frozen`.
Each runner gets an emptied environment: no inherited variables, no bytecode cache reads or writes in the
package (PYTHONPYCACHEPREFIX points at an empty directory), and a new results directory.
"""
import json
import math
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
TOOLKIT = os.path.normpath(os.path.join(PACKAGE, "..", "..", "toolkit"))
sys.path.insert(0, TOOLKIT)

from prt import integrity  # noqa: E402

FRESH = os.path.join(PACKAGE, "rerun-env")
PYTHON = os.path.join(FRESH, ".venv", "bin", "python")
TOLERANCE = 1e-12
EXCLUDED_KEYS = {"seconds", "time"}
RUNS = (
    ("run_reproduction.py", "reproduction", "rerun-reproduction", ("reproduction.json", "progress.jsonl")),
    ("run_extension.py", "extension", "rerun-extension", ("extension.json", "progress.jsonl")),
)


def clean_env():
    home = os.path.join(FRESH, "home")
    prefix = os.path.join(FRESH, "pycache-" + time.strftime("%Y%m%d%H%M%S"))
    os.makedirs(home, exist_ok=True)
    os.makedirs(prefix)
    return {"PATH": "/usr/bin:/bin", "HOME": home, "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPYCACHEPREFIX": prefix, "PYTHONNOUSERSITE": "1"}


def diff(a, b, path, out, compared):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in EXCLUDED_KEYS:
                continue
            if k not in a or k not in b:
                out.append({"field": f"{path}/{k}", "sealed": a.get(k, "<absent>"), "rerun": b.get(k, "<absent>")})
                continue
            diff(a[k], b[k], f"{path}/{k}", out, compared)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append({"field": path, "sealed": f"list of {len(a)}", "rerun": f"list of {len(b)}"})
            return
        for i, (x, y) in enumerate(zip(a, b)):
            diff(x, y, f"{path}[{i}]", out, compared)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool) \
            and not isinstance(b, bool):
        compared.append(path)
        same = (math.isnan(a) and math.isnan(b)) or abs(a - b) <= TOLERANCE
        if not same:
            out.append({"field": path, "sealed": a, "rerun": b, "abs_diff": abs(a - b)})
    else:
        compared.append(path)
        if a != b:
            out.append({"field": path, "sealed": a, "rerun": b})


def load(path):
    if path.endswith(".jsonl"):
        with open(path) as f:
            return [json.loads(line) for line in f if line.strip()]
    with open(path) as f:
        return json.load(f)


def main():
    commands, receipts, differences, compared, runs = [], [], [], [], []
    for script, sealed_dir, new_dir, files in RUNS:
        cmd = [PYTHON, os.path.join(PACKAGE, "scripts", script), "--out-name", new_dir]
        receipt_path = os.path.join(PACKAGE, "results", "receipts", f"{new_dir}.receipt.json.gz")
        rec = integrity.run_with_receipt(cmd, receipt_path, cwd=PACKAGE, timeout=3600, env=clean_env())
        commands.append(" ".join(cmd))
        receipts.append(os.path.relpath(receipt_path, PACKAGE))
        runs.append({"script": script, "out_dir": f"results/{new_dir}", "returncode": rec["returncode"],
                     "seconds": rec["seconds"], "stdout": rec["stdout"].strip()})
        if rec["returncode"] != 0:
            differences.append({"field": f"{script} exit code", "sealed": 0, "rerun": rec["returncode"],
                                "stderr_tail": rec["stderr"][-2000:]})
            continue
        for name in files:
            a = load(os.path.join(PACKAGE, "results", sealed_dir, name))
            b = load(os.path.join(PACKAGE, "results", new_dir, name))
            diff(a, b, f"results/{sealed_dir}/{name}", differences, compared)
    record = {
        "label": "clean rerun",
        "environment": "fresh venv rerun-env/.venv from environment/uv.lock via `UV_NO_CACHE=1 uv sync --python "
                       "3.12 --frozen`; uv cache disabled; each runner started with an emptied environment "
                       "(PATH=/usr/bin:/bin, new HOME, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX on an empty "
                       "directory, PYTHONNOUSERSITE=1); new results directories",
        "python": PYTHON.replace(PACKAGE + os.sep, ""),
        "commands": [c.replace(PACKAGE + os.sep, "") for c in commands],
        "runs": runs,
        "receipts": receipts,
        "compared": sorted(set(p.split("[")[0] for p in compared)),
        "compared_leaf_count": len(compared),
        "excluded_fields": sorted(EXCLUDED_KEYS),
        "tolerances": {"numbers": f"absolute difference at most {TOLERANCE}", "strings and booleans": "exact"},
        "matched": not differences,
        "differences": differences,
    }
    with integrity.open_new(os.path.join(PACKAGE, "results", "rerun.json")) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(f"compared {len(compared)} fields; differences {len(differences)}; matched {record['matched']}")


if __name__ == "__main__":
    main()
