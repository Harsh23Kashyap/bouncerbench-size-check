# Protocol: an output bouncer against a model-free size control

## Status at registration

UNRUN; locally frozen. Written and sealed on 2026-12-09 before either sealed runner was executed. Before the seal, only the development slice was scored with this package's code (BASELINE_FIDELITY.md, results/exposure-ledger.md).

## Question

When an LLM output bouncer rejects an agent-written SWE-bench patch, how much of its recall on incorrect patches could a rule that sees only the size of the patch and ticket reach, at the same false-bounce rate?

## Hypothesis

Codex CLI's recall on incorrect patches is higher than the better of two model-free controls, each set to bounce the same share of correct patches as Codex does. Mechanism: incorrect patches are longer on average and bouncers bounce long patches more (paper Fig. 3); a bouncer that judges the code should still separate correct from incorrect patches once size is matched.

## Data

- Released per-task labels of 6 output bouncers (Claude 3.7 Sonnet, GPT-4.1, Gemma3 27B q8_0, o4-mini, Qwen3 32B q8_0, Codex CLI) and the 642 sampled patches with their SWE-bench test results, from github.com/uw-swag/BouncerBench at commit 94c157d. Pinned by sha256 in environment/inputs.json.
- The 6 input-bouncer label files and 1,699 input tasks, for the Table II reproduction only.
- A patch is incorrect when any fail-to-pass or pass-to-pass test fails (the paper's ground truth).

## Evaluation cohort

- Rule fixed now: an output task is in the development slice when the first 8 hex digits of sha256(instance_id), read as an integer, are divisible by 5 (src/cohort.py). The evaluation cohort is every other output task: 507 of 642 tasks, 318 incorrect and 189 correct, from 12 repositories.
- The development slice (135 tasks, 87 incorrect, 10 repositories) was used before the seal for the scorer check and the discriminating-power check, and is excluded from the primary analysis. It enters only the full-642 point estimates, reported as secondary.
- The reproduction of Tables II and III uses all 642 output and 1,699 input tasks, as the paper does.

## Methods

1. Reproduction (scripts/run_reproduction.py): re-score every released label with src/metrics.py and compare all 48 cells of Tables II and III at the printed precision.
2. Controls, computed on the evaluation cohort only (src/control.py, src/features.py):
   - Features: log of patch characters, added lines, removed lines, files changed and hunks; whether a changed path contains "test"; log of ticket words.
   - Control A: L2 logistic regression (C = 1.0) on the standardised features plus a one-hot repository indicator. Each task's score is the mean of 5 out-of-fold predictions from 5-fold stratified splits with seeds 1 to 5, so no task's own label enters its score.
   - Control B: log patch characters alone, no fitting.
   - Operating point: each control's recall is read off its ROC curve at the bouncer's own false-bounce rate on the cohort, with linear interpolation between thresholds (reachable by randomising between them).
3. Gap statistic per bouncer: bouncer recall on incorrect patches minus the larger of control A's and control B's recall at the bouncer's false-bounce rate, recomputed inside every bootstrap replicate.

## Control

The strongest equally informed control available without a model: the better of a fitted size-and-repository rule and patch length alone, at a matched false-bounce rate. Both see only what the bouncer sees (ticket, patch, repository). They do not see test results, the reference patch or the submitting agent. Taking the better of the two per replicate favours the control, which makes a positive gap harder to get.

## Primary endpoint

Gap for Codex CLI on the evaluation cohort, with a 95% repository-cluster bootstrap percentile interval. Numerical target: the interval's lower bound above 0. Decision: lower bound above 0, "bouncer above control"; upper bound below 0, "control above bouncer"; interval inside [-0.05, 0.05], "tie within margin"; anything else, "inconclusive".

## Analysis plan

- Independent unit: the instance (one sampled patch each). Clustering: repository, 12 clusters in the cohort; django supplies most of the tasks, so the cluster bootstrap is the primary interval and a task-level bootstrap is reported beside it.
- Bootstrap: 10,000 resamples for each of 5 seeds (101 to 105), pooled into 50,000 replicates for the interval; the 5 per-seed intervals are reported too. Replicates without both classes are dropped and counted. Control scores are held fixed across replicates; only the operating point and recalls are recomputed.
- Minimum detectable effect and sample size: on the development slice the projected cluster-bootstrap half-width at the cohort size of 507 was 0.075 to 0.095 (standard error about 0.04 to 0.05), so the design detects a gap of about 0.11 to 0.13 with 80% power at the 5% level. The development estimates of the gap were 0.33 (Codex against length alone) and 0.51 (against control A), so the design can resolve the endpoint if the cohort resembles the slice.
- Operating-point floor: the bouncer must make at least 20 false bounces in the cohort, otherwise its gap is reported as inconclusive for lack of an operating point.
- Discordant-pair floor for the Codex minus o4-mini macro F comparison: at least 30 tasks where the two disagree; below that the ordering is reported without an interval.
- Equivalence margin for a tie: 5 percentage points of recall.
- Inconclusive: the interval crosses 0 and extends beyond the margin on either side, or fewer than 95% of the requested replicates are finite.

## Secondary measures

- The gap with intervals for all 6 output bouncers.
- Control recall at each bouncer's operating point for control A, control B and a stricter leave-one-repository-out control without the repository indicator; AUC of each control.
- The primary gap with a task-level bootstrap interval; the gap with each repository dropped in turn; the gap with Codex's forced bounces (tool-error fallbacks) recoded as accepts.
- True-bounce minus false-bounce rate (Youden J) for Codex and o4-mini within patch-length terciles of the cohort, each with a cluster interval.
- Codex minus o4-mini macro F on the cohort with a cluster interval and the count of discordant tasks.
- Point estimates of all of the above on the full 642 tasks.

## Costs

CPU only, no model calls, 0 USD. Expected run time: under 5 seconds for the reproduction and about 7 minutes for the extension (synthetic preflight, FEASIBILITY.md).

## Rerun tolerance

The code is deterministic (fixed seeds, no threads in the statistics). A clean rerun from a fresh environment must reproduce every number in reproduction.json and extension.json exactly, ignoring only the "seconds" fields and progress timestamps; a difference above 1e-12 in any statistic is a failed rerun and is reported beside the affected result.

## Failure handling

- A runner that stops (seal mismatch, input hash mismatch, existing output directory, exception) leaves its log and progress file in place. A correction goes in AMENDMENT-1.md and a new results directory; the failed directory is kept.
- A Tables II or III cell that does not match is reported as a mismatch and not tuned. The extension does not depend on the table match and still runs.
- If the control produces a non-finite score, the run stops; the fix is an amendment.

## Validation scope

A separately implemented validator (validate/, later stage) will recompute the primary gap point estimate and the Codex operating point from the released files without importing src/, and will run corruption tests (flipped labels, shuffled scores) that it must reject. Interval computation is validated only by the clean rerun, not by an independent implementation.

## Unrun

- Both sealed runs, at this registration:
  `cd <toolkit> && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_reproduction.py`
  `cd <toolkit> && python3 -m prt heavy -- <package>/environment/.venv/bin/python <package>/scripts/run_extension.py`
  Here <package> is this package's directory and <toolkit> the research toolkit's directory on the local machine.
- The clean rerun (same commands with `--out-name rerun-reproduction` and `--out-name rerun-extension`, after a fresh `uv sync --frozen` into a new environment).
- The separately implemented validator.
- Fresh bouncer runs with any model; a second sampled patch per instance; the UTBoost relabelling check; Table IV and Fig. 4.
