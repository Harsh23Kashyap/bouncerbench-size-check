# tests

23 pytest tests: 15 for the metrics, the cohort split, the controls and the runner guards, and 8 for the AMENDMENT-1 code (control C, the chance-baseline share, the jackknife, the refit bootstrap, reading the paper's prompt, label parsing, Fleiss' kappa and the amendment guard).

Run from the package folder: `environment/.venv/bin/python -m pytest -q tests`. Expected: 23 passed.
