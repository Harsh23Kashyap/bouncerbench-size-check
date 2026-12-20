# AMENDMENT-1: pinned control A, a code-embedding control, the chance baseline and refit intervals

## Status at registration

UNRUN; locally frozen on 2026-12-10 in results/freeze-amendment-1.json, after the sealed runs of PROTOCOL.md, the clean rerun, the separately implemented validator and an outside review. PROTOCOL.md, its seal (results/freeze.json) and every earlier output stay as they are. The new runs write only to new directories: results/amendment-1-embeddings, results/amendment-1, results/amendment-1-bouncer and results/amendment-1-bouncer-summary. The seal is self-attested on this laptop; it records file hashes and a time, nothing more.

## Why this amendment

1. The validator refitted control A from the text of PROTOCOL.md and got Codex control A recall 94/318 (gap 0.311) where the sealed run reported 98/318 (gap 0.299). PROTOCOL.md names the features but not how they are parsed or which columns are standardised.
2. Controls A and B have AUC 0.602 and 0.551 on the cohort. A reader can call them weak; a control that reads the code itself answers that.
3. Recalls were compared without the recall that chance gives at the same false-bounce rate.
4. The sealed interval holds the cross-fitted control scores fixed, so it leaves out the uncertainty of fitting control A.
5. The paper ran each bouncer once (its runner passes seed 44 to every ollama call). No run here had more than one sampling seed.

## What was known before this seal

- Every number in results/extension, results/rerun-extension, results/reproduction and results/extension-validation.json, and the outside review of them.
- An authored diagnostic run in this stage (scripts/diagnose_control_a.py, record results/diagnostics/control-a-scaling.json): on the 507 cohort tasks, reading lines with str.split("\n") instead of str.splitlines() changes no task's features (0 of 507), and reading the test flag from the b/ path with case kept instead of the lowercased whole diff --git line changes no task's flag (0 of 507). The whole 94 vs 98 difference comes from the scaling: with the 12 repository indicator columns left unscaled, Codex control A recall is 94/318 and the gap 0.311; with them standardised together with the 7 features, as src/control.py does, it is 98/318 and 0.299. max_iter 1000 or 2000 changes nothing. An earlier note in CONTINUATION.md named the test flag and line splitting as the cause; that note was wrong.
- Development-slice checks only: 3 patch and 3 ticket embeddings timed (no labels read); 4 local bouncer calls on development tasks for timing and parsing (labels seen, not joined to the ground truth); one code-path run of scripts/run_amendment1.py on the 135 development tasks with random 64-dimensional vectors in place of embeddings.
- Not computed before this seal: any embedding of a cohort task, any control C score, any refit interval, any local bouncer call on a cohort task.

## Changes

### 1. Control A, pinned as the sealed code computes it

The pin is the code hashed in results/freeze.json on 2026-12-09 at 01:28 IST, before any sealed run (src/features.py, src/control.py). It was chosen before the diagnostic above ran, so the pin adds no choice made after seeing a result.

- A patch is the released string, unstripped. Lines come from str.splitlines().
- Patch characters: len(patch) in Python code points. Ticket words: len(problem_statement.split()).
- Files: lines that start with "diff --git". Hunks: lines that start with "@@". Added lines: lines that start with "+" and not "+++". Removed lines: lines that start with "-" and not "---".
- Test-path flag: 1 when any line that starts with "diff --git", lowercased, contains "test".
- The 7 features are log1p of characters, added, removed, files, hunks and ticket words, plus the flag. One-hot repository columns follow, one per repository present, sorted by name.
- One StandardScaler is fit on the training fold over all columns, the repository columns included. scikit-learn 1.6.1 LogisticRegression(C=1.0, max_iter=2000), L2 penalty, lbfgs.
- Folds: StratifiedKFold(n_splits=5, shuffle=True, random_state=seed) for seeds 1 to 5 over the cohort in CSV order; a task's score is the mean of its 5 out-of-fold probabilities.

The amendment run recomputes control A this way and checks it against the sealed run: control A and B recall at all 6 bouncers' false-bounce rates, the 6 sealed gaps and control A's AUC must match within 1e-12.

### 2. Control C: code embeddings with the same cross-fitting

- Embeddings: Qwen/Qwen3-Embedding-0.6B, revision 97b0c614be4d77ee51c0cef4e5f07c00f9eb65b3 (Apache-2.0), file hashes in environment/amendment-1-inputs.json, float32 weights, one text per forward pass, at most 8,192 tokens (the tokenizer appends its end-of-text token), hidden state of the last token scaled to unit length, no instruction prefix. The patch and the ticket are embedded separately: 2 vectors of 1,024 numbers per task.
- Control C columns: patch vector, ticket vector, then control A's 7 features and repository columns (2,067 columns on the cohort). One scaler over all columns on the training fold.
- Learner: L2 logistic regression with the penalty chosen inside each training fold: LogisticRegressionCV(Cs = 10^k for k from -4 to 1 in steps of 0.5, inner StratifiedKFold(5, shuffle=True, random_state=seed), scoring by log loss, max_iter=5000), refit on the whole training fold.
- Cross-fitting: the same 5 outer splits and seeds 1 to 5 as control A; a task's score is the mean of its 5 out-of-fold probabilities. No task's own label enters its score.
- Two variants are reported beside it and do not enter the amended primary: C at control A's fixed penalty C = 1.0 ("C_fixed_penalty"), and C on the two embeddings alone ("C_embeddings_only").

### 3. Chance baseline

A rule that bounces a random share f of patches, whatever they contain, has recall f at false-bounce rate f. Every recall read at a false-bounce rate f is reported with f beside it and with its recall above chance, recall minus f. The gap does not change, since f cancels. New secondary measure: the best control's share of the bouncer's recall above chance, (best control recall - f) / (bouncer recall - f), with best taken over controls A, B and C, for Codex CLI and o4-mini, with a repository-cluster interval.

### 4. Intervals that refit the controls

The sealed interval, and the amended primary interval below, are conditional on the fitted control scores: replicates resample tasks but keep each task's score. Two refit checks are added.

- Refit cluster jackknife: for each of the 12 repositories, drop it, cross-fit controls A and C again on the other 11 (B needs no fit), and recompute the gap on the remaining tasks. Standard error sqrt(11/12 times the sum of squared deviations of the 12 values from their mean); 95% interval: the full-cohort gap plus or minus the t quantile with 11 degrees of freedom times that error. For the gap against A, B and C and against A and B, for Codex CLI and o4-mini.
- Refit cluster bootstrap of the sealed statistic (best of A and B): 10,000 repository-cluster resamples with numpy default_rng([301, i]) for replicate i; inside each, control A is cross-fitted again (5 seeds, StratifiedGroupKFold so copies of one task stay in one fold). Percentile interval; replicates without both classes are dropped and counted. Control C is not refit inside this bootstrap: at about 1,400 penalty-path fits per replicate it does not fit the budget.

### 5. Stretch: a local open-weight bouncer with 5 sampling seeds

- Model: qwen2.5:7b-instruct-q4_K_M (Qwen2.5-7B-Instruct, 4-bit Q4_K_M) on the shared ollama server (0.32.1), digest pinned. It is not one of the paper's bouncers.
- Prompt: the paper's system prompt (prompts/output_bouncer.txt), its user template and its response schema (explanation, then one of 4 labels), read at run time from the pinned clone; BROAD_MISSING_KEY_ASPECTS and INCORRECT count as a bounce, as in the paper.
- Sampling: temperature 0.6 (the paper's runner gives 0.6 to its qwen deployments), seeds 1 to 5, context 8,192 tokens (the shared server's cap; the paper used 32,000), at most 1,024 new tokens, 2 requests at a time.
- Tasks: the first 100 cohort tasks of random.Random(2026).shuffle over the cohort's CSV order, all 5 seeds per task before the next task. A prompt over 7,000 tokens, counted with the Qwen2.5 tokenizer, loses whole lines from the end of the patch until it fits; truncated prompts are counted.
- Replies: each is appended to calls.jsonl as it arrives. A reply that is not valid JSON with a known label is kept and counted as a bounce, the paper's convention for a failed call. A transport error is kept and retried, up to 3 attempts.
- Summary (tasks with a reply for all 5 seeds): per seed, the confusion counts, recall, false-bounce rate, chance recall, macro F and the gap against A, B and C (control scores from the cohort fit, restricted to these tasks) with a 10,000-replicate cluster interval; mean, standard deviation, minimum and maximum of each across seeds; the mean-over-seeds gap with a 50,000-replicate cluster interval; the 3-of-5 majority vote; pairwise agreement and Fleiss' kappa; the released Codex CLI, o4-mini and Qwen3 32B decisions on the same tasks.
- The false-bounce floor of 20 applies to every gap. With about 37 correct patches among 100 tasks a 7B model may not reach it; then its gaps are inconclusive by rule and the seed spread is the result.

## Amended primary endpoint

Codex CLI's recall on incorrect patches minus the best of controls A, B and C at its own false-bounce rate, on the 507-task evaluation cohort, with a 95% repository-cluster percentile interval from 5 seeds (201 to 205) of 10,000 resamples, control scores held fixed. Target: lower bound above 0. Decision words, margin, the false-bounce floor and the 95% finite-replicate rule are those of PROTOCOL.md. The sealed primary endpoint (best of A and B) stays the sealed result; this one is reported beside it as amended.

## Analysis plan

- Every bouncer's gap against A and B, against A, B and C, and against all five controls; each control's recall and recall above chance at every bouncer's false-bounce rate; the AUC of each control.
- Interval for every bouncer's gap against A, B and C (5 x 10,000, seeds 201 to 205). Share of recall above chance for Codex CLI and o4-mini (5 x 10,000, seeds 211 to 215). Task-level interval for the amended primary.
- Refit jackknife and refit bootstrap as in change 4. If a refit interval's lower bound is at or below 0 while the conditional bound is above 0, the report says the verdict depends on holding the control scores fixed.
- Point estimates of the above on all 642 tasks, with every control fit on the 642.
- The 8 worker processes of the refit steps run with one BLAS thread each.

## Costs

0 USD. Embedding 1,284 texts on the laptop GPU, about 10 minutes (development timing: 0.25 to 0.45 s for a short text, 8 s for 5,701 tokens). Analysis on CPU, about 10 minutes. Stretch: 500 calls; development calls took 15 to 117 s each with 2 in flight on the shared server, so 1 to 8 hours, run detached.

## Rerun tolerance

- The analysis is deterministic given embeddings.npz: a rerun must match within 1e-12, ignoring "seconds" and progress timestamps.
- Embeddings on the GPU: a development repeat of one text gave a largest difference of 0.0; a rerun must match each element within 1e-5, and the analysis is then repeated from the rerun's embeddings and compared within 1e-12 only if the embeddings match exactly.
- The stretch samples at temperature 0.6 on a shared server that batches requests, so it is not claimed to be bitwise reproducible; a rerun, if run, reports per-call decision agreement.

## Failure handling

As in PROTOCOL.md: a runner that stops keeps its log, progress file and receipt; a correction goes in AMENDMENT-2.md with a new directory. A stopped stretch run may be resumed with --resume, which appends only (task, seed) pairs that have no reply and never rewrites a line. A non-finite control score stops the run.

## Validation scope

The separately implemented validator must reproduce control A exactly under the pinned rules (98/318 at 36/189, gap 0.299), recompute the control C scores from embeddings.npz and the amended primary point estimate, and recompute the stretch's per-seed counts from calls.jsonl. The refit intervals are validated by a clean rerun only.

## Unrun

At this seal, all four amendment runs. Commands, from the toolkit directory, with <package> this package's folder:

- `PRT_HEAVY_GB=10 python3 -m prt heavy -- python3 <package>/scripts/amendment1_receipt.py --receipt results/receipts/amendment-1-embeddings.receipt.json.gz --timeout 7200 -- <package>/environment/embed/.venv/bin/python <package>/scripts/run_amendment1_embed.py`
- `PRT_HEAVY_GB=4 python3 -m prt heavy -- python3 <package>/scripts/amendment1_receipt.py --receipt results/receipts/amendment-1.receipt.json.gz --timeout 7200 -- <package>/environment/.venv/bin/python <package>/scripts/run_amendment1.py`
- `PRT_HEAVY_GB=7 python3 -m prt heavy -- python3 <package>/scripts/amendment1_receipt.py --receipt results/receipts/amendment-1-bouncer.receipt.json.gz --timeout 43200 -- <package>/environment/embed/.venv/bin/python <package>/scripts/run_amendment1_bouncer.py`, then the same wrapper with receipt amendment-1-bouncer-summary and scripts/run_amendment1_bouncer_summary.py.

Not planned: the stretch on all 507 tasks, refitting control C inside the bootstrap, a second embedding model.
