"""AMENDMENT-1 stretch run: the paper's output-bouncer prompt on a local 4-bit Qwen2.5-7B, 5 sampling seeds.

The first 100 evaluation-cohort tasks of a fixed shuffled order, all 5 seeds per task, so a stopped run still leaves
a random subset with every seed. Each reply is appended to calls.jsonl as it arrives and never rewritten. A reply that does not parse
is kept and counted as a bounce, the paper's convention for a failed call; only transport errors are retried, and each
failed attempt is kept too. --resume asks only for (task, seed) pairs that have no reply yet.
"""
import argparse
import json
import os
import random
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PACKAGE, "src"))

import amendguard  # noqa: E402
import data  # noqa: E402
import local_bouncer as lb  # noqa: E402
from cohort import split  # noqa: E402

MODEL = "qwen2.5:7b-instruct-q4_K_M"
SEEDS = (1, 2, 3, 4, 5)
TEMPERATURE = 0.6
NUM_CTX = 8192
NUM_PREDICT = 1024
PARALLEL = 2
ATTEMPTS = 3
ORDER_SEED = 2026
MAX_TASKS = 100


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-name", default="amendment-1-bouncer")
    ap.add_argument("--resume", action="store_true")
    args = ap.parse_args()
    out_dir = os.path.join(PACKAGE, "results", args.out_name)
    if args.resume and not os.path.isdir(out_dir):
        raise SystemExit("nothing to resume")
    integrity = amendguard.start(out_dir, allow_existing=args.resume)
    pins = amendguard.amendment_inputs()
    problems = amendguard.check_files(pins["paper_prompt_files"], data.repo_dir())
    problems += amendguard.check_files({"tokenizer.json": pins["bouncer_model"]["tokenizer_sha256"]},
                                       os.path.dirname(lb.DEFAULT_TOKENIZER))
    if lb.model_digest(MODEL) != pins["bouncer_model"]["ollama_digest"]:
        problems.append(f"ollama model {MODEL} missing or its digest differs from the pin")
    if problems:
        raise SystemExit("refusing to run: " + "; ".join(problems))
    progress = os.path.join(out_dir, "progress.jsonl")
    calls_path = os.path.join(out_dir, "calls.jsonl")
    done = set()
    if os.path.exists(calls_path):
        with open(calls_path) as f:
            for line in f:
                rec = json.loads(line)
                if rec["status"] == "reply":
                    done.add((rec["instance_id"], rec["seed"]))
    integrity.append_progress(progress, {"step": "resume" if args.resume else "start", "replies_on_disk": len(done),
                                         "time": time.strftime("%Y-%m-%dT%H:%M:%S%z")})

    _, held = split(data.load_output_tasks())
    order = list(range(len(held)))
    random.Random(ORDER_SEED).shuffle(order)
    work = [(held[i], s) for i in order[:MAX_TASKS] for s in SEEDS if (held[i]["instance_id"], s) not in done]
    builder = lb.PromptBuilder(data.repo_dir())
    labels = builder.schema["properties"]["label"]["enum"]
    lock = threading.Lock()
    started = time.time()

    def call(item):
        task, seed = item
        user, tokens, truncated = builder.build(task["patch"], task["problem_statement"])
        options = {"seed": seed, "temperature": TEMPERATURE, "num_ctx": NUM_CTX, "num_predict": NUM_PREDICT}
        rec = {}
        for attempt in range(1, ATTEMPTS + 1):
            t0 = time.time()
            base = {"instance_id": task["instance_id"], "seed": seed, "attempt": attempt, "truncated": truncated,
                    "prompt_tokens_counted": tokens}
            try:
                reply = lb.chat(MODEL, builder.system, user, builder.schema, options)
                label = lb.parse_label(reply["message"]["content"], labels)
                rec = {**base, "status": "reply", "label": label, "parsed": label is not None,
                       "bounce": int(label is None or label in lb.BOUNCE_LABELS),
                       "prompt_eval_count": reply.get("prompt_eval_count"), "eval_count": reply.get("eval_count"),
                       "done_reason": reply.get("done_reason"), "seconds": round(time.time() - t0, 2),
                       "content": reply["message"]["content"]}
            except Exception as exc:  # kept as a failed attempt, then retried
                rec = {**base, "status": "error", "error": repr(exc)[:500], "seconds": round(time.time() - t0, 2)}
            with lock, open(calls_path, "a") as f:
                f.write(json.dumps(rec) + "\n")
            if rec["status"] == "reply":
                return rec
            time.sleep(10 * attempt)
        return rec

    replies = 0
    with ThreadPoolExecutor(PARALLEL) as ex:
        for i, rec in enumerate(ex.map(call, work), 1):
            replies += rec.get("status") == "reply"
            if i % 25 == 0 or i == len(work):
                integrity.append_progress(progress, {"step": "calls", "done": i, "of": len(work), "replies": replies,
                                                     "seconds": round(time.time() - started)})
    integrity.append_progress(progress, {"step": "done", "replies_this_run": replies, "requested": len(work)})
    print(f"{replies} of {len(work)} calls answered in {time.time() - started:.0f} s")


if __name__ == "__main__":
    main()
