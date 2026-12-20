"""AMENDMENT-1 run 1: embed every released patch and ticket (642 tasks) with the pinned local embedding model."""
import argparse
import json
import os
import platform
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PACKAGE, "src"))

import numpy as np  # noqa: E402

import amendguard  # noqa: E402
import data  # noqa: E402
import embedding  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-name", default="amendment-1-embeddings")
    args = ap.parse_args()
    out_dir = os.path.join(PACKAGE, "results", args.out_name)
    integrity = amendguard.start(out_dir)
    pins = amendguard.amendment_inputs()
    problems = amendguard.check_files(pins["embedding_model"]["files"], embedding.model_dir())
    if problems:
        raise SystemExit("refusing to run: " + "; ".join(problems))
    started = time.time()
    progress = os.path.join(out_dir, "progress.jsonl")
    integrity.append_progress(progress, {"step": "start", "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})

    tasks = data.load_output_tasks()
    model = embedding.Embedder()
    integrity.append_progress(progress, {"step": "model loaded", "device": model.device})
    vectors = {"patch": [], "ticket": []}
    tokens = {"patch_used": [], "patch_full": [], "ticket_used": [], "ticket_full": []}
    for i, t in enumerate(tasks):
        for kind, text in (("patch", t["patch"]), ("ticket", t["problem_statement"])):
            vec, used, full = model.embed(text)
            if not np.all(np.isfinite(vec)):
                raise FloatingPointError(f"non-finite embedding for {t['instance_id']} {kind}")
            vectors[kind].append(vec)
            tokens[f"{kind}_used"].append(used)
            tokens[f"{kind}_full"].append(full)
        if (i + 1) % 50 == 0 or i + 1 == len(tasks):
            integrity.append_progress(progress, {"step": "embedded", "tasks": i + 1,
                                                 "seconds": round(time.time() - started, 1)})

    ids = np.array([t["instance_id"] for t in tasks])
    path = os.path.join(out_dir, "embeddings.npz")
    with integrity.open_new(path, "xb") as f:
        np.savez(f, instance_id=ids, patch=np.array(vectors["patch"], dtype=np.float32),
                 ticket=np.array(vectors["ticket"], dtype=np.float32),
                 **{k: np.array(v, dtype=np.int64) for k, v in tokens.items()})
    import torch
    import transformers
    meta = {
        "evidence": "actual local execution",
        "model": pins["embedding_model"]["name"], "revision": pins["embedding_model"]["revision"],
        "model_file_sha256": pins["embedding_model"]["files"], "device": model.device, "dtype": "float32",
        "pooling": "last token (end-of-text token appended by the tokenizer), unit length",
        "max_tokens": embedding.MAX_TOKENS, "tasks": len(tasks),
        "patches_truncated": int(sum(f > u for f, u in zip(tokens["patch_full"], tokens["patch_used"]))),
        "tickets_truncated": int(sum(f > u for f, u in zip(tokens["ticket_full"], tokens["ticket_used"]))),
        "versions": {"torch": torch.__version__, "transformers": transformers.__version__, "numpy": np.__version__,
                     "python": platform.python_version()},
        "embeddings_sha256": integrity.sha256_file(path),
        "seconds": round(time.time() - started, 3),
    }
    with integrity.open_new(os.path.join(out_dir, "meta.json")) as f:
        json.dump(meta, f, indent=1)
        f.write("\n")
    integrity.append_progress(progress, {"step": "done", "tasks": len(tasks)})
    print(f"embedded {len(tasks)} tasks on {model.device} in {meta['seconds']:.1f} s; "
          f"truncated patches {meta['patches_truncated']}, tickets {meta['tickets_truncated']}")


if __name__ == "__main__":
    main()
