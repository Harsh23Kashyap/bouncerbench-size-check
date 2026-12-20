# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-09 before this package's own scorer was run on any task. The Verdict was added after the development-slice run.

## Reported

From N. S. Mathews and M. Nagappan, arXiv 2506.17812 v1:

- Table III (output bouncer, 642 patches, 405 incorrect): Codex CLI row macro F 0.690, O-Score 0.320, recall on incorrect patches (R_b) 61.0%, false bounces on correct patches (FNR_a) 16.9%. o4-mini row 0.612, 0.203, 46.2%, 13.1%. The other four rows: Claude 3.7 Sonnet 0.347, -0.100, 7.9%, 2.5%; GPT-4.1 0.356, -0.076, 8.6%, 1.7%; Gemma3 27B 0.301, -0.119, 3.2%, 1.7%; Qwen3 32B 0.405, -0.033, 15.3%, 6.3%.
- Table II (input bouncer, 1,699 tickets, 650 vague): o4-mini macro F 0.592, I-Score 0.271, R_b 26.8%, FNR_a 5.4%; Codex 0.561, 0.258, 21.5%, 4.0%; Claude 0.422, 0.209, 4.0%, 0.6%; GPT-4.1 0.500, 0.233, 12.9%, 2.0%; Gemma3 0.399, 0.198, 1.7%, 0.3%; Qwen3 0.466, 0.232, 8.8%, 1.3%.

## Ours

- No bouncer is rerun. The six models need paid APIs (o4-mini, GPT-4.1, Claude, Codex CLI) or long local runs (Qwen3 32B and Gemma3 27B at q8_0). The baseline is an exact re-scoring of the released per-task labels in outputs/ at commit 94c157d of github.com/uw-swag/BouncerBench, pinned by sha256 in environment/inputs.json. Evidence label: released-output replay.
- Metrics are reimplemented from the paper's Section III-D definitions (src/metrics.py), not copied from the repository. Ground truth for a patch is "incorrect" when any fail-to-pass or pass-to-pass test fails, as in the paper.
- Before the seal the scorer runs on the development slice only: the output tasks whose instance-id hash falls in the slice rule in src/cohort.py (about 1 in 5). The slice has no reported numbers of its own, so the development check compares our scorer with scikit-learn's independent macro F and recall on the same slice.
- The full-set comparison against Tables II and III is the first step of the sealed run (scripts/run_reproduction.py).
- Prior evidence: the reader stage's stdlib probe (an authored diagnostic, separate code) already matched all 48 cells of Tables II and III on the full set.

## Tolerance

- Development slice: our confusion counts, macro F and R_b for every one of the 6 output bouncers and 6 input bouncers equal scikit-learn's values on the same tasks (absolute difference below 1e-12). Any difference is a scorer bug to fix before the seal.
- Full set, sealed run: every cell of Tables II and III equals the reported value after rounding to the reported precision (3 decimals for macro F, I-Score and O-Score; 1 decimal for percentages). Task counts must be 642 output tasks with 405 incorrect and 1,699 input tasks with 650 vague. One mismatching cell fails the reproduction; it is reported, not tuned away.

## Verdict

Development slice (run 2026-12-09, scripts/dev_baseline.py, record results/dev/baseline-dev.json, sha256 9e3b492b426caf6af6c340006ffb7585bc1d05ae34e81989f486c089698861ef, console log results/dev/baseline-dev.log): within tolerance. The slice holds 135 of 642 output tasks (87 incorrect) and 329 of 1,699 input tasks (123 vague). For all 12 bouncer rows the largest absolute difference between our macro F or R_b and scikit-learn's was 0.0. Evidence label: released-output replay.

The slice also shows the paper's output ordering: macro F Codex 0.724, o4-mini 0.666, Qwen3 0.406, GPT-4.1 0.391, Claude 0.370, Gemma3 0.288, the same order as Table III. Neither forced Codex bounce falls in the slice.

Full set: not yet run by this package's scorer. It is step 1 of the sealed run. Until then the only full-set evidence is the reader-stage probe (authored diagnostic), which matched all 48 cells.
