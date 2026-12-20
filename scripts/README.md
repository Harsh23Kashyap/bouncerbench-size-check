# scripts

- run_reproduction.py: re-scores Tables II and III from the released outputs. `--out-name` picks the results folder (default reproduction).
- run_extension.py: the sealed size-control comparison. `--out-name` as above (default extension).
- rerun_clean.py: runs both from a fresh environment (rerun-env/.venv, built with `UV_NO_CACHE=1 uv sync --frozen`) and compares every field with the sealed outputs within 1e-12; writes results/rerun.json.
- dev_baseline.py and dev_power_check.py: development-slice checks run before the seal.
- AMENDMENT-1 (sealed in results/freeze-amendment-1.json): run_amendment1_embed.py embeds every patch and ticket (environment/embed/.venv); run_amendment1.py adds control C, the chance baseline and refit intervals (environment/.venv); run_amendment1_bouncer.py and run_amendment1_bouncer_summary.py run and summarise the local 5-seed bouncer; amendment1_receipt.py wraps each run in a receipt; diagnose_control_a.py is the authored diagnostic behind the pinned control A rules.

Run from the package folder with environment/.venv/bin/python. Both sealed runners refuse to overwrite an existing results folder.
