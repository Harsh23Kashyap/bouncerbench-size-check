"""Runs one AMENDMENT-1 command inside prt.integrity.run_with_receipt and exits with its return code.

Usage: amendment1_receipt.py --receipt results/receipts/<name>.receipt.json.gz --timeout <s> -- <command ...>
"""
import argparse
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PACKAGE = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PACKAGE, "src"))

import runguard  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--receipt", required=True)
    ap.add_argument("--timeout", type=int, default=3600)
    ap.add_argument("command", nargs=argparse.REMAINDER)
    args = ap.parse_args()
    cmd = args.command[1:] if args.command[:1] == ["--"] else args.command
    path = os.path.join(PACKAGE, args.receipt)
    print("started", time.strftime("%Y-%m-%dT%H:%M:%S%z"), flush=True)
    rec = runguard.integrity.run_with_receipt(cmd, path, cwd=PACKAGE, timeout=args.timeout)
    print(json.dumps({"returncode": rec["returncode"], "seconds": rec["seconds"], "timed_out": rec["timed_out"]}))
    print(rec["stdout"][-2000:])
    print(rec["stderr"][-2000:], file=sys.stderr)
    print("finished", time.strftime("%Y-%m-%dT%H:%M:%S%z"), flush=True)
    sys.exit(0 if rec["returncode"] == 0 else 1)


if __name__ == "__main__":
    main()
