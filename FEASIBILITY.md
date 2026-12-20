# Feasibility

Checked 2026-12-09 on an Apple M4 Pro (14 cores, 48 GB), macOS 26.7.3, 32 GB free disk at the end of the check.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Locked packages (environment/uv.lock, sha256 b8fc5d6b278a12f564ebe0b1b06faec87f3173cc5a5c998be9ffc0c0357cc1d4): numpy 2.2.6, scipy 1.15.3, scikit-learn 1.6.1, pytest 8.4.1, plus their dependencies joblib 1.6.0 and threadpoolctl 3.8.0 (13 entries in the lock including the project).
- No GPU, model, API key or network access is needed for any run.

## Install commands actually used

```
cd environment
uv lock --python 3.12
uv sync --python 3.12
```

## Inputs

- github.com/uw-swag/BouncerBench at commit 94c157d7ed871852114061a064f216af67af4b7a, cloned with `git clone --depth 1` into the shared cache (cache/src/uw-swag-BouncerBench). No licence, so nothing from it is copied into this package; the runners read it in place. 14 files are pinned by sha256 in environment/inputs.json (the two task CSVs and the 12 single-call and Codex output files used by Tables II and III), and every runner checks them before it starts.
- Hugging Face uw-swag/output-bouncer and uw-swag/input-bouncer (MIT) hold the same tasks; the runners use the repository CSVs because the bouncer outputs are keyed to them.
- PatchDiff, Zenodo 18251378 (CC-BY-4.0), used only for the overlap check that ruled out the relabelling idea.

## Preflight

- Unit tests: `environment/.venv/bin/python -m pytest -q tests`: 15 passed in 2.09 s.
- Development-slice scorer check (scripts/dev_baseline.py): our scorer equals scikit-learn on all 12 rows (largest difference 0.0); see BASELINE_FIDELITY.md.
- Logistic fit check on the development slice: scikit-learn's fitted probabilities agree with an independent scipy BFGS fit of the same penalised likelihood within 0.0007. numpy 2.2.6 with Apple Accelerate prints spurious matmul overflow warnings during the fit; the control code suppresses them and instead raises if any score is not finite.
- Bootstrap timing on synthetic data with 507 tasks: 0.58 ms per replicate, so the sealed extension (about 14 statistics times 50,000 replicates) should take about 7 minutes on CPU. The reproduction run takes under 5 seconds.

## Disk

The package's own data stays under 1 MB of JSON. The shared cache holds the repository (195 MB), the PatchDiff zip (60 MB) and the small files extracted from it.
