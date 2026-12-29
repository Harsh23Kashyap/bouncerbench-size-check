# Independent validators

The three historical validators import no code from src/ or scripts/. The amended and stretch validators share metric helpers from validate_bouncer.py, so they are separate from the producer but not three wholly independent implementations.

- `validate_bouncer.py`: 167 recorded gating passes and 11 rejected corruptions. It did not reproduce control A exactly: it obtained 94/318 rather than 98/318, and nine dependent secondary comparisons fell outside its range. Its parsing-range rule and bootstrap tolerance were selected after the mismatch. This validator fits controls and runs a 2,000-replicate bootstrap.
- `validate_amendment1.py`: 227 recorded gating passes and 17 rejected corruptions. It pins control A’s scaling and refits A and C from retained inputs and embeddings. It does not regenerate embeddings, independently recompute the intervals, or validate control C on all 642 tasks.
- `validate_stretch.py`: 124 recorded gating passes and 13 rejected corruptions. It reparses the 500 saved replies and checks counts, task membership and agreement. Prompt truncation is checked by the recorded flag; token counts and bootstrap intervals are not independently recomputed.

These counts describe archived executions. The main and amended validators require the pinned upstream clone, with `BOUNCERBENCH_REPO` set, and the paper LaTeX source at their retained cache path. The amended validator also needs private embeddings and checkpoint files. The stretch validator needs the upstream inputs, private raw calls and control-score archive. Those private inputs are not included in this public release.

Use a distinct `VALIDATION_OUT` path for any new validation. Existing records refuse overwrite. Install the locked analysis dependencies in an external environment and run from the repository root. Do not treat these research validators as website smoke tests. The public saved-data projection check and case-card checker are described in website/README.md.
