"""Clean rerun for AMENDMENT-1, from fresh environments, compared with the sealed and amendment outputs.

Fresh environments: rerun-env-a1/main and rerun-env-a1/embed, built from copies of environment/uv.lock and
environment/embed/uv.lock with `UV_NO_CACHE=1 uv sync --python 3.12 --frozen` (the embed build is retried here if
it is missing). Each runner gets an emptied environment (no inherited variables, bytecode cache off) and writes a
new results directory; nothing earlier is overwritten. Rules from AMENDMENT-1 "Rerun tolerance":
- reproduction, extension and the AMENDMENT-1 analysis: every number within 1e-12, strings exact, "seconds" and
  "time" ignored;
- embeddings: every element within 1e-5;
- the stretch bouncer (temperature 0.6, shared server) is not rerun.
The earlier rerun record results/rerun.json is copied byte for byte to results/rerun.v1.json and embedded.

Run detached through prt heavy:
  cd <toolkit> && PRT_HEAVY_GB=6 python3 -m prt heavy -- <package>/rerun-env-a1/main/.venv/bin/python <package>/scripts/rerun_amendment1.py
"""
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
import time


HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
TOOLKIT = os.path.normpath(os.path.join(PACKAGE, "..", "..", "toolkit"))
sys.path.insert(0, TOOLKIT)

from prt import integrity  # noqa: E402

FRESH = os.path.join(PACKAGE, "rerun-env-a1")
PY_MAIN = os.path.join(FRESH, "main", ".venv", "bin", "python")
PY_EMBED = os.path.join(FRESH, "embed", ".venv", "bin", "python")
TOL = 1e-12
EMB_TOL = 1e-5
EXCLUDED_KEYS = {"seconds", "time"}
LOG = os.path.join(PACKAGE, "private", "scratch", "stage10-r4", "rerun-amendment1.log")
RUNS = (
    ("run_reproduction.py", PY_MAIN, "reproduction", "rerun-a1-reproduction", ("reproduction.json", "progress.jsonl"), 3600),
    ("run_extension.py", PY_MAIN, "extension", "rerun-a1-extension", ("extension.json", "progress.jsonl"), 7200),
    ("run_amendment1.py", PY_MAIN, "amendment-1", "rerun-amendment-1", ("amendment-1.json", "progress.jsonl"), 14400),
    ("run_amendment1_embed.py", PY_EMBED, "amendment-1-embeddings", "rerun-amendment-1-embeddings", ("meta.json",), 14400),
)


def say(msg):
    with open(LOG, "a") as f:
        f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S%z')} {msg}\n")


def embed_env_works():
    """A venv whose python exists but whose packages never installed must not count as present."""
    if not os.path.exists(PY_EMBED):
        return False
    p = subprocess.run([PY_EMBED, "-c", "import torch, transformers, numpy, sklearn"], capture_output=True)
    return p.returncode == 0


def build_embed_env():
    if embed_env_works():
        return "present"
    env = dict(os.environ, UV_NO_CACHE="1", UV_HTTP_TIMEOUT="300", UV_HTTP_RETRIES="8")
    for attempt in range(1, 7):
        shutil.rmtree(os.path.join(FRESH, "embed", ".venv"), ignore_errors=True)
        p = subprocess.run(["/opt/homebrew/bin/uv", "sync", "--python", "3.12", "--frozen"],
                           cwd=os.path.join(FRESH, "embed"), env=env, capture_output=True, text=True)
        say(f"embed env build attempt {attempt} exit {p.returncode}: {p.stderr.strip()[-300:]}")
        if p.returncode == 0 and embed_env_works():
            return f"built on attempt {attempt}"
        time.sleep(30)
    return "failed after 6 attempts"


def clean_env(tag):
    home = os.path.join(FRESH, "home")
    prefix = os.path.join(FRESH, f"pycache-{tag}-" + time.strftime("%Y%m%d%H%M%S"))
    os.makedirs(home, exist_ok=True)
    os.makedirs(prefix)
    return {"PATH": "/usr/bin:/bin", "HOME": home, "PYTHONDONTWRITEBYTECODE": "1",
            "PYTHONPYCACHEPREFIX": prefix, "PYTHONNOUSERSITE": "1", "HF_HUB_OFFLINE": "1",
            "TRANSFORMERS_OFFLINE": "1"}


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
        if not ((math.isnan(a) and math.isnan(b)) or abs(a - b) <= TOL):
            out.append({"field": path, "sealed": a, "rerun": b, "abs_diff": abs(a - b)})
    else:
        compared.append(path)
        if a != b:
            out.append({"field": path, "sealed": a, "rerun": b})


def load(path):
    with open(path) as f:
        if path.endswith(".jsonl"):
            return [json.loads(line) for line in f if line.strip()]
        return json.load(f)


def npz_compare(np, a_path, b_path, tol, label, out, compared):
    a, b = np.load(a_path), np.load(b_path)
    if sorted(a.files) != sorted(b.files):
        out.append({"field": label, "sealed": sorted(a.files), "rerun": sorted(b.files)})
        return {}
    largest = {}
    for k in a.files:
        x, y = a[k], b[k]
        compared.append(f"{label}/{k}")
        if x.shape != y.shape or x.dtype.kind != y.dtype.kind:
            out.append({"field": f"{label}/{k}", "sealed": str(x.shape), "rerun": str(y.shape)})
            continue
        if x.dtype.kind in "fc":
            d = float(np.max(np.abs(x.astype(np.float64) - y.astype(np.float64)))) if x.size else 0.0
            largest[k] = d
            if not d <= tol:
                out.append({"field": f"{label}/{k}", "largest_abs_diff": d, "tolerance": tol})
        elif not np.array_equal(x, y):
            out.append({"field": f"{label}/{k}", "sealed": "array", "rerun": "differs"})
    return largest


def sha(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    import numpy as np
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    say("start")
    old, keep = os.path.join(PACKAGE, "results", "rerun.json"), os.path.join(PACKAGE, "results", "rerun.v1.json")
    if not os.path.exists(keep):
        shutil.copyfile(old, keep)
    v1 = load(keep)
    if load(old) != v1 and not load(old).get("previous_runs"):
        raise SystemExit("results/rerun.v1.json differs from the record it should copy")
    embed_env = build_embed_env()
    say(f"embed env: {embed_env}")
    commands, receipts, differences, compared, runs, not_run = [], [], [], [], [], []
    emb_largest = {}
    for script, py, sealed_dir, new_dir, files, timeout in RUNS:
        if not os.path.exists(py) or (py == PY_EMBED and not embed_env_works()):
            not_run.append({"script": script, "reason": f"fresh environment missing ({embed_env})"})
            say(f"{script} not run: no {py}")
            continue
        cmd = [py, os.path.join(PACKAGE, "scripts", script), "--out-name", new_dir]
        receipt_path = os.path.join(PACKAGE, "results", "receipts", f"{new_dir}.receipt.json.gz")
        say(f"{script} start")
        rec = integrity.run_with_receipt(cmd, receipt_path, cwd=PACKAGE, timeout=timeout, env=clean_env(new_dir))
        say(f"{script} exit {rec['returncode']} in {rec['seconds']} s")
        commands.append(" ".join(cmd))
        receipts.append(os.path.relpath(receipt_path, PACKAGE))
        runs.append({"script": script, "out_dir": f"results/{new_dir}", "returncode": rec["returncode"],
                     "seconds": rec["seconds"], "stdout": rec["stdout"].strip()[-500:]})
        if rec["returncode"] != 0:
            differences.append({"field": f"{script} exit code", "sealed": 0, "rerun": rec["returncode"],
                                "stderr_tail": rec["stderr"][-2000:]})
            continue
        for name in files:
            a = load(os.path.join(PACKAGE, "results", sealed_dir, name))
            b = load(os.path.join(PACKAGE, "results", new_dir, name))
            if name == "meta.json":
                a = {k: v for k, v in a.items() if k != "embeddings_sha256"}
                b = {k: v for k, v in b.items() if k != "embeddings_sha256"}
            diff(a, b, f"results/{sealed_dir}/{name}", differences, compared)
        if script == "run_amendment1.py":
            npz_compare(np, os.path.join(PACKAGE, "results", sealed_dir, "control-scores.npz"),
                        os.path.join(PACKAGE, "results", new_dir, "control-scores.npz"), TOL,
                        f"results/{sealed_dir}/control-scores.npz", differences, compared)
        if script == "run_amendment1_embed.py":
            emb_largest = npz_compare(np, os.path.join(PACKAGE, "results", sealed_dir, "embeddings.npz"),
                                      os.path.join(PACKAGE, "results", new_dir, "embeddings.npz"), EMB_TOL,
                                      f"results/{sealed_dir}/embeddings.npz", differences, compared)
    emb_exact = None
    if emb_largest:
        emb_exact = all(v == 0.0 for k, v in emb_largest.items() if k in ("patch", "ticket"))
    record = {
        "label": "clean rerun",
        "scope": "AMENDMENT-1 round: the sealed reproduction and extension runners and the AMENDMENT-1 analysis and "
                 "embedding runners, each into a new results directory. The stretch bouncer is not rerun "
                 "(AMENDMENT-1 Rerun tolerance: temperature 0.6 on a shared server).",
        "environment": "fresh venvs rerun-env-a1/main and rerun-env-a1/embed from copies of environment/uv.lock and "
                       "environment/embed/uv.lock via `UV_NO_CACHE=1 uv sync --python 3.12 --frozen`; uv cache "
                       "disabled; each runner started with an emptied environment (PATH=/usr/bin:/bin, new HOME, "
                       "PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX on an empty directory, PYTHONNOUSERSITE=1, "
                       "Hugging Face offline); new results directories",
        "embed_environment": embed_env,
        "commands": [c.replace(PACKAGE + os.sep, "") for c in commands],
        "runs": runs,
        "not_run": not_run,
        "receipts": receipts,
        "compared": sorted(set(p.split("[")[0] for p in compared)),
        "compared_leaf_count": len(compared),
        "excluded_fields": sorted(EXCLUDED_KEYS) + ["meta.json embeddings_sha256 (the elements are compared)"],
        "tolerances": {"numbers": f"absolute difference at most {TOL}", "strings and booleans": "exact",
                       "embeddings": f"each element within {EMB_TOL}"},
        "embeddings_largest_abs_diff": emb_largest,
        "embeddings_exact": emb_exact,
        "analysis_from_rerun_embeddings": ("not needed: the rerun embeddings equal the sealed ones element for "
                                           "element, so the analysis input is the same" if emb_exact else
                                           "not run: AMENDMENT-1 repeats it only when the embeddings match exactly"
                                           if emb_largest else "not run: no embedding rerun"),
        "matched": not differences and not not_run,
        "differences": differences,
        "previous_runs": [{"record": "results/rerun.v1.json", "sha256": sha(keep), "content": v1}],
    }
    tmp = old + ".tmp"
    with open(tmp, "w") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    os.replace(tmp, old)
    say(f"compared {len(compared)} fields; differences {len(differences)}; not run {len(not_run)}; "
        f"matched {record['matched']}")


if __name__ == "__main__":
    main()
