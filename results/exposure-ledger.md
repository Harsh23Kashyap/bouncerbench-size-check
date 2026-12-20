# Exposure ledger

Every look at task labels or bouncer outputs before the seal, newest last.

| Date | What was looked at | Tasks | Purpose | Seen quantities |
|---|---|---|---|---|
| 2026-12-09 | Reader-stage probe over all released outputs (authored diagnostic) | 642 output, 1,699 input | Check that Tables II and III can be recomputed | The 48 published cells, which are public, plus Codex and o4-mini output confusion counts. No patch-feature or control statistic was computed. |
| 2026-12-09 | Overlap of the 237 test-passing sampled patches with PatchDiff's released patches and manual labels | 237 output | Decide whether the relabelling extension is feasible | 214 of 237 instances are in SWE-bench Verified; 11 of 237 patches match a PatchDiff patch text exactly; 1 of those 11 carries a PatchDiff "incorrect" label. No bouncer output was joined. |
| 2026-12-09 | Value counts of the sample CSV (repositories, agents, benchmark split, pass fractions) | 642 output | Design the cohort split and features | Counts only; no bouncer output or feature-label association. |
| 2026-12-09 | Development-slice scorer check (scripts/dev_baseline.py) | 135 output, 329 input (development slice only) | Baseline fidelity before the seal | Per-bouncer confusion counts, macro F, R_b, FNR_a, O-Score and I-Score on the slice; agreement with scikit-learn. |
| 2026-12-09 | Development-slice discriminating-power check (scripts/dev_power_check.py) | 135 output (development slice only) | Check that the design resolves the endpoint and shows the paper's ordering | Gap estimates on the slice: Codex 0.51 against control A and 0.33 against length alone; o4-mini 0.37 and 0.21; bootstrap standard deviations; Codex minus o4-mini macro F 0.058. Design change from this look: control A was weaker than length alone on the slice, so the primary endpoint takes the better of the two controls in every replicate. |
| 2026-12-09 | Logistic fit cross-check (scipy BFGS against scikit-learn) | 135 output (development slice only) | Rule out a numerical fault behind matmul warnings | Largest probability difference 0.0007; no outcome statistic. |
| 2026-12-09 | Synthetic-data timing of one bootstrap replicate | 0 real tasks | Run-time estimate | 0.58 ms per replicate. |

The evaluation cohort (507 output tasks outside the slice) has not been scored with this package's code for any extension statistic. Its Codex false-bounce count (36) follows from the reader-stage probe's full-set count (40) minus the slice count (4), so it was known before the seal. results/dev/power-dev.log holds the matmul warnings printed by that run, which preceded the warning guard added to src/control.py.

## After the sealed runs: looks before AMENDMENT-1 was sealed (2026-12-10)

| Date | What was looked at | Tasks | Purpose | Seen quantities |
|---|---|---|---|---|
| 2026-12-09 | Sealed runs, clean rerun and separately implemented validation (results/extension, results/rerun-extension, results/extension-validation.json) and an outside review of them | 507 cohort, 642 full | The first study | Every number in those records. |
| 2026-12-10 | Control A decomposition (authored diagnostic, scripts/diagnose_control_a.py, results/diagnostics/control-a-scaling.json) | 507 cohort | Find why the validator's control A gave 94/318 | Line splitting and the test-flag reading change 0 of 507 tasks' features; scaling the repository columns or not moves Codex control A recall between 98/318 and 94/318 (gap 0.299 or 0.311). |
| 2026-12-10 | Embedding and local bouncer preflights | 3 and 4 development tasks | Timing and parsing | Run times, token counts and 4 bouncer labels; no join to the ground truth. |
| 2026-12-10 | Code-path run of scripts/run_amendment1.py with random vectors in place of embeddings | 135 development tasks | Catch crashes before the seal | Development-slice statistics against random-vector controls; not a result. |

No cohort task was embedded, scored by control C or sent to the local bouncer before results/freeze-amendment-1.json was written.
