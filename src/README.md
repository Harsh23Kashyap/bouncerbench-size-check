# src

Library code the runners import. Run nothing here directly.

- data.py: reads the released BouncerBench outputs and checks them against environment/inputs.json.
- metrics.py: macro F, O-Score, I-Score, recall and false-bounce rates, following the paper's definitions.
- reported.py: the paper's printed Table II and III values, for comparison.
- cohort.py: the 507/135 evaluation and development split by sha256 of the instance id.
- features.py and control.py: the 7 size features and controls A and B (cross-fitted logistic regression, log patch length); control C (code embeddings) is built by scripts/run_amendment1.py under AMENDMENT-1.
- bootstrap.py: repository-cluster and task-level bootstrap.
- runguard.py: refuses to run when the seal or the inputs changed, or when the output folder exists.
- AMENDMENT-1 modules: amendguard.py (checks results/freeze.json and results/freeze-amendment-1.json), embedding.py (local code embeddings for control C), amendment.py (control C, the chance-baseline share, the refit jackknife and bootstrap), local_bouncer.py (the paper's output-bouncer prompt sent to a local 4-bit model; the prompt is read from the pinned clone at run time).

Tests: `environment/.venv/bin/python -m pytest -q tests` from the package folder.
