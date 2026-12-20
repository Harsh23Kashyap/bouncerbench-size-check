"""Third attempt at the clean rerun's embedding step alone. The first was killed (exit -9 at 600 of 642 tasks); the
second (scripts/rerun_amendment1_embed_only.py, 11 Dec 09:57) stopped after "model loaded" and left no receipt and
no record.

results/rerun.json keeps the first attempt untouched (matched false, one difference: the embedding runner's exit
code). This script runs scripts/run_amendment1_embed.py from the same fresh venv (rerun-env-a1/embed) with the same
emptied environment into a new directory, results/rerun-amendment-1-embeddings-3, compares it with the sealed
results/amendment-1-embeddings by the AMENDMENT-1 rule (each embedding element within 1e-5, meta.json fields exact
apart from "seconds" and "embeddings_sha256"), and writes its own record, results/rerun-embeddings-3.json.

Run detached through prt heavy:
  cd <toolkit> && PRT_HEAVY_GB=10 python3 -m prt heavy -- <package>/rerun-env-a1/main/.venv/bin/python <package>/scripts/rerun_amendment1_embed_attempt3.py
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import rerun_amendment1 as ra  # noqa: E402

NEW_DIR = "rerun-amendment-1-embeddings-3"
RECORD = os.path.join(ra.PACKAGE, "results", "rerun-embeddings-3.json")


def main():
    import numpy as np
    if os.path.exists(RECORD):
        raise SystemExit(f"refusing to overwrite {RECORD}")
    ra.say("embed-only third attempt: start")
    if not ra.embed_env_works():
        raise SystemExit("fresh embed venv does not import torch and transformers")
    script = os.path.join(ra.PACKAGE, "scripts", "run_amendment1_embed.py")
    cmd = [ra.PY_EMBED, script, "--out-name", NEW_DIR]
    receipt_path = os.path.join(ra.PACKAGE, "results", "receipts", f"{NEW_DIR}.receipt.json.gz")
    rec = ra.integrity.run_with_receipt(cmd, receipt_path, cwd=ra.PACKAGE, timeout=14400, env=ra.clean_env(NEW_DIR))
    ra.say(f"embed-only third attempt: exit {rec['returncode']} in {rec['seconds']} s")
    differences, compared, largest = [], [], {}
    if rec["returncode"] != 0:
        differences.append({"field": "run_amendment1_embed.py exit code", "sealed": 0, "rerun": rec["returncode"],
                            "stderr_tail": rec["stderr"][-2000:]})
    else:
        sealed = os.path.join(ra.PACKAGE, "results", "amendment-1-embeddings")
        new = os.path.join(ra.PACKAGE, "results", NEW_DIR)
        a, b = (ra.load(os.path.join(d, "meta.json")) for d in (sealed, new))
        a = {k: v for k, v in a.items() if k != "embeddings_sha256"}
        b = {k: v for k, v in b.items() if k != "embeddings_sha256"}
        ra.diff(a, b, "results/amendment-1-embeddings/meta.json", differences, compared)
        largest = ra.npz_compare(np, os.path.join(sealed, "embeddings.npz"), os.path.join(new, "embeddings.npz"),
                                 ra.EMB_TOL, "results/amendment-1-embeddings/embeddings.npz", differences, compared)
    exact = all(largest.get(k) == 0.0 for k in ("patch", "ticket")) if largest else None
    record = {
        "label": "clean rerun",
        "scope": "The embedding step of the AMENDMENT-1 clean rerun, run a third time alone. The first "
                 "attempt (results/rerun.json, runs[3]) was killed with signal 9 after 600 of 642 tasks. Its "
                 "receipt shows no timeout and no Python error; the stderr holds only the tokenizer's length "
                 "warning, which the sealed run also met. The second attempt (results/rerun-amendment-1-embeddings-2) "
                 "stopped after loading the model and wrote no receipt and no record.",
        "first_attempt": {"record": "results/rerun.json", "sha256": ra.sha(os.path.join(ra.PACKAGE, "results",
                                                                                         "rerun.json")),
                          "out_dir": "results/rerun-amendment-1-embeddings", "returncode": -9,
                          "tasks_embedded_before_kill": 600},
        "second_attempt": {"script": "scripts/rerun_amendment1_embed_only.py",
                           "out_dir": "results/rerun-amendment-1-embeddings-2", "receipt": None, "record": None,
                           "last_progress": "model loaded"},
        "environment": "fresh venv rerun-env-a1/embed built from a copy of environment/embed/uv.lock with "
                       "`UV_NO_CACHE=1 uv sync --python 3.12 --frozen`; emptied environment (PATH=/usr/bin:/bin, new "
                       "HOME, PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX on an empty directory, "
                       "PYTHONNOUSERSITE=1, Hugging Face offline); new results directory",
        "command": " ".join(cmd).replace(ra.PACKAGE + os.sep, ""),
        "returncode": rec["returncode"],
        "seconds": rec["seconds"],
        "stdout": rec["stdout"].strip()[-500:],
        "receipt": os.path.relpath(receipt_path, ra.PACKAGE),
        "compared": sorted(set(p.split("[")[0] for p in compared)),
        "compared_leaf_count": len(compared),
        "tolerances": {"embeddings": f"each element within {ra.EMB_TOL}", "meta.json": "exact, apart from seconds "
                       "and embeddings_sha256 (the elements are compared)"},
        "embeddings_largest_abs_diff": largest,
        "embeddings_exact": exact,
        "matched": rec["returncode"] == 0 and not differences,
        "differences": differences,
    }
    with ra.integrity.open_new(RECORD) as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    ra.say(f"embed-only third attempt: compared {len(compared)} fields; differences {len(differences)}; "
           f"matched {record['matched']}")


if __name__ == "__main__":
    main()
