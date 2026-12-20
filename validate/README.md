# validate

Three separately written checks. None imports anything from src/ or scripts/; each was written from the released files, PROTOCOL.md, AMENDMENT-1.md and the paper's metric definitions. The two AMENDMENT-1 validators reuse the scoring helpers of the first one.

- validate_bouncer.py: the reproduction and the sealed extension. Record: results/extension-validation.json, 167 of 167 gating checks passed and 11 of 11 planted corruptions rejected. It refit control A without scaling the repository columns and got 94/318 where the sealed run has 98/318; 9 of 24 control A dependent secondary values were outside its 8-reading range. AMENDMENT-1 pins the rule.
- validate_amendment1.py: control A under the AMENDMENT-1 pin, control C refit from embeddings.npz, the chance baseline, the amended primary point estimate, every control A dependent value of the sealed run, hashes and seals. Record: results/amendment-1-validation.json, 227 of 227 gating checks, 17 of 17 corruptions rejected. Codex control A recall 98/318, the sealed value; saved control A and C scores equal its fits within 6e-14.
- validate_stretch.py: the local bouncer run (100 tasks x 5 seeds), parsed again from calls.jsonl. Record: results/amendment-1-stretch-validation.json, 124 of 124 gating checks, 13 of 13 corruptions rejected, the shuffled-lines control accepted.

Intervals are left to the clean rerun (results/rerun.json).

Run from the package folder (each refuses to overwrite its record; set VALIDATION_OUT to a new path for a repeat):

```
VALIDATION_OUT="$(mktemp -d)/validation.json" environment/.venv/bin/python validate/validate_bouncer.py
VALIDATION_OUT="$(mktemp -d)/validation.json" environment/.venv/bin/python validate/validate_amendment1.py
VALIDATION_OUT="$(mktemp -d)/validation.json" environment/.venv/bin/python validate/validate_stretch.py
```

validate_bouncer.py and validate_amendment1.py need the BouncerBench clone (`BOUNCERBENCH_REPO`).
