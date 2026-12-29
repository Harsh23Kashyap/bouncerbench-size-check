# Research scripts

These are the retained research runners, separate from the saved-data website build. Their historical results are already included; executing them is a new run with additional input and compute requirements.

- `run_reproduction.py` re-scores released outputs for Tables II and III. It requires the pinned upstream clone, the original seal and analysis dependencies. `--out-name` chooses a new results folder.
- `run_extension.py` fits the size controls and generates statistical resamples. It is not a saved-output validator. It has the same clone, seal and environment requirements.
- `rerun_clean.py` creates a fresh environment, runs research scripts and writes a comparison record. It is not a public-site build step, and an existing results/rerun.json must not be overwritten.
- `dev_baseline.py` and `dev_power_check.py` are historical development-slice probes.
- `run_amendment1_embed.py` generates embeddings. `run_amendment1.py` adds control C and refit intervals; it needs retained embeddings and fits controls again. The bouncer and bouncer-summary scripts run and summarize the local five-seed experiment. `amendment1_receipt.py` records execution; `diagnose_control_a.py` is the historical scaling diagnostic.

Run retained scripts from the repository root using the external Python environment described in environment/README.md. When they import `prt.integrity`, set `PYTHONPATH=vendor`. The vendored helper is not the full historical toolkit scheduler. Environment variables accepted by individual scripts do not override hard-coded cache paths in every other tool.

The sealed runners check their seals and inputs before creating a new output directory. Preserve that refusal behavior and all historical outputs. The unsuccessful embedding regeneration remains recorded; no command here establishes a successful rerun merely by being available.
