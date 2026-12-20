# Findings

Study of N. S. Mathews and M. Nagappan, "Is Your Automated Software Engineer Trustworthy?" (BouncerBench), arXiv 2506.17812 v1, using the released bouncer outputs at commit 94c157d of github.com/uw-swag/BouncerBench. The bouncer decisions are the authors' released labels, re-scored on this laptop's CPU. The size controls are logistic regressions and a length rule fitted here; the code-embedding control uses a local 0.6B embedding model; one small local bouncer was run as a stretch check. The protocol and its amendment were sealed on this laptop before their runs. The seal records file hashes and a time, and it is self-attested.

## Primary result

Question: when an output bouncer rejects an agent-written SWE-bench patch, how much of its recall on incorrect patches could a rule that sees only the size of the patch and ticket reach at the same false-bounce rate?

The evaluation cohort is 507 output tasks (318 incorrect, 189 correct, 12 repositories). It excludes a 135-task development slice. The controls were cross-fitted on the cohort itself (5 folds, 5 seeds), so no task's own label enters its score, but the cohort is not held out from the controls.

Codex CLI bounced 193 of 318 incorrect patches (recall 0.607) while bouncing 36 of 189 correct ones (false-bounce rate 0.190). At that same false-bounce rate, the better of the two sealed size controls (A and B below) bounced 98 of 318 incorrect patches (recall 0.308). So the comparison is recall 0.308 against 0.607 at Codex's false-bounce rate, against these two controls. The gap is 0.299, with a 95% repository-cluster bootstrap interval of 0.167 to 0.381 (50,000 of 50,000 replicates finite, 5 seeds of 10,000). The sealed target was a lower bound above 0, so the verdict under the sealed rule is "bouncer above control". Evidence label: separately implemented local validation (control A validated under AMENDMENT-1 at 98/318; the first validator got 94/318 before the pin) and clean rerun.

Part of each recall is chance. A rule that bounces a random 0.190 of patches has recall 0.190 at that false-bounce rate. Above chance, control A gets 0.118 and Codex 0.416, so the control reaches about 0.283 of Codex's recall above chance, not half of it.

The interval holds each task's cross-fitted control score fixed across replicates, so it is conditional on those scores and leaves out the uncertainty of fitting the control. Two checks that refit the control give a 12-repository jackknife interval of 0.157 to 0.441 and a refit cluster bootstrap interval of 0.205 to 0.396 (10,000 of 10,000 replicates, control A cross-fitted again inside each). Both lower bounds stay above 0. The refit bootstrap interval sits higher than the conditional one; the reason was not examined, so it is not read as a tightening.

With the code-embedding control C added (AMENDMENT-1), the best of controls A, B and C at Codex's false-bounce rate is C, with 103 of 318 incorrect patches bounced (recall 0.324, 0.133 above chance). The gap against the best of the three is 0.283 (90 of 318), 95% repository-cluster interval 0.158 to 0.338 with control scores held fixed; the refit jackknife gives 0.170 to 0.396. Against the best of the three, the control's share of Codex's recall above chance is 0.320 (95% cluster interval 0.206 to 0.601). Evidence label: separately implemented local validation for control C's recall and the gap 0.283; actual local execution for the share and for every interval in this paragraph, which no validator recomputed. All of it is computed from the sealed embeddings; the clean rerun matched the analysis but did not regenerate the embeddings (see What held exactly).

## The control beside it

- Control A, a cross-fitted L2 logistic regression on 7 surface features (log patch characters, added lines, removed lines, files, hunks, log ticket words, and a test-path flag) plus one indicator column per repository: recall 98 of 318 (0.308) at Codex's false-bounce rate, AUC 0.602. It reads size features, but it was fitted on the cohort's labels, so its scores carry what those labels say about each repository's failure rate. Without the repository indicator, in a leave-one-repository-out fit, it reaches 76 of 318 (0.239), AUC 0.564.
- Control B, log patch length alone with no fitting: recall 88 of 318 (0.277), AUC 0.551.
- Control C, the same cross-fitted logistic regression on Qwen3-Embedding-0.6B vectors of the patch and the ticket plus control A's columns, with the penalty chosen inside each training fold: recall 103 of 318 (0.324), AUC 0.617. On the embeddings alone its AUC is 0.614.

The primary gap uses the better of the controls inside every bootstrap replicate, which favours the control. All three controls are weak by construction, and a richer one could close more of the gap.

## Reproduction of the paper

All 48 of 48 cells of Tables II and III match the paper at its printed precision when the released labels are re-scored, with counts 642 output tasks (405 incorrect) and 1,699 input tasks (650 vague). That includes the Table III Codex CLI row (macro F 0.690, O-Score 0.320, recall on incorrect patches 61.0%, false bounces on correct patches 16.9%, from 247 true bounces and 40 false bounces) and the Table II o4-mini row (macro F 0.592). Evidence label: separately implemented local validation.

## Secondary results

- o4-mini, the only other released bouncer with enough false bounces: recall 140 of 318 (0.440) at 26 of 189 false bounces (0.138); best of controls A and B recall 0.223; gap 0.217, 95% cluster interval 0.064 to 0.281 with scores held fixed, refit jackknife 0.056 to 0.378. Against the best of A, B and C the gap is 0.201 (64 of 318), conditional interval 0.028 to 0.240, but the refit jackknife gives -0.038 to 0.441. So o4-mini's verdict against all three controls depends on holding the control scores fixed. Evidence label: separately implemented local validation for the two point gaps; the intervals were checked only by the clean rerun of the analysis, and the values against control C rest on the sealed embeddings.
- Claude 3.7 Sonnet, GPT-4.1, Gemma3 27B and Qwen3 32B make 6, 4, 4 and 12 false bounces in the cohort. The protocol requires at least 20 for an operating point, so all 4 gaps are inconclusive by rule.
- Codex gap with a task-level bootstrap instead of the cluster bootstrap: 0.163 to 0.401 for the sealed gap and 0.149 to 0.374 for the gap against A, B and C. Both cluster intervals are narrower than their task-level ones.
- Codex sealed gap with each repository dropped in turn, control scores held fixed: 0.250 (django dropped) to 0.337 (sympy dropped). Validated under AMENDMENT-1 (all 12 values recomputed exactly); the first validator, before the pin, could not reproduce 5 of them. Refitting the controls without the dropped repository, the gap against A, B and C runs from 0.235 (pytest dropped) to 0.294 (sphinx dropped), and 0.267 with django dropped.
- 2 of 507 Codex decisions in the cohort are forced bounces from a tool error ("ERROR: FAILED TO PROCESS"). Recoding them as accepts gives a sealed gap of 0.314.
- Within patch-length terciles, Codex's true-bounce rate minus false-bounce rate (Youden J) is 0.461 (0.383 to 0.582) in the shortest third, 0.436 (0.361 to 0.639) in the middle third and 0.318 (-0.020 to 0.426) in the longest third, against 0.416 pooled. The longest third's interval includes 0.
- On the cohort, Codex macro F minus o4-mini macro F is 0.084 (95% cluster interval 0.053 to 0.131), from 113 tasks where the two disagree.
- On all 642 tasks, with every control fitted on the 642 including the development slice (point estimates only): Codex gap 0.306 against A and B, 0.272 against A, B and C, and 0.244 against all five control variants, where the embeddings-only control is the best (recall 0.365).

## Stretch: a local bouncer with 5 sampling seeds

Qwen2.5-7B-Instruct (4-bit) was run as an output bouncer with the paper's prompt and label schema on the first 100 cohort tasks of a fixed shuffle (67 incorrect, 33 correct, 11 repositories), 5 sampling seeds each, 500 of 500 replies, 0 transport errors, 10 prompts cut to fit an 8,192-token context (the paper used 32,000). It is not one of the paper's bouncers.

- Per seed it bounced 9 to 13 of 67 incorrect patches (recall 0.134 to 0.194, mean 0.161) at 1 to 3 of 33 false bounces. The false-bounce counts are far below the protocol's floor, so every seed's gap is inconclusive by rule. The mean-over-seeds gap against the best of A, B and C is -0.024, 95% cluster interval -0.504 to 0.077.
- All 5 seeds agree on 79 of 100 tasks; Fleiss' kappa is 0.555. One run per bouncer, as in the paper, would not show this spread.
- On the same 100 tasks, the released Codex CLI decisions bounce 44 of 67 incorrect patches at 6 of 33 false bounces.
- Evidence label: separately implemented local validation for the counts, spread and agreement; the stretch intervals were not validated, and the stretch was not rerun (temperature 0.6 on a shared server).

## Closest prior work

A 10-paper novelty search, run after these results (IDEAS.md), found the length baseline in nearby work: patch length alone has AUC 0.52 against an LLM verifier's 0.89 on 300 SWE-bench Verified patches (arXiv 2511.16708), and token count alone beats a 7B code LLM in vulnerability detection (Zenodo 24240432). The paper itself notes that its bouncers struggle with longer patches. None of the 10 papers, 3 more screened by abstract, or the 4 citing works found compares BouncerBench's bouncers with a size or embedding control at each bouncer's own false-bounce rate. The citation search may be incomplete: one citation API refused the request.

## What failed

- The planned extension did not survive its overlap check. The idea was to relabel "correct" patches using public lists of test-passing but behaviourally different patches. Only 11 of 237 test-passing patches in the sample match a patch in the PatchDiff release (Zenodo 18251378), and 1 of those 11 is labelled incorrect there. The UTBoost list was not located. The size-control comparison replaced it before the protocol was sealed.
- The first separately written validator did not reproduce control A. Its reading of the feature list gave Codex control A recall 94 of 318 and a gap of 0.311 against the reported 98 of 318 and 0.299, and 9 of 24 control A dependent secondary values fell outside its range. Its range rule and tolerance were chosen after that mismatch. A later diagnostic found the cause: the sealed code standardises the 12 repository columns together with the 7 features, and the validator left them unscaled. Line splitting and the test-path rule changed 0 of 507 tasks. AMENDMENT-1 pinned control A as the sealed code computes it, and a second validator then reproduced 98 of 318, the gap 0.299 and every drop-one-repository value exactly.
- The clean rerun of the code embeddings was killed with signal 9 after 600 of 642 tasks, so control C's embeddings have not been regenerated in a clean environment.

## What held exactly

- First round: the first validator recomputed, within 1e-12, all 14 input hashes, the 642/405/1,699/650 counts, every confusion matrix and full-precision metric behind Tables II and III, the 507/135 split, the Codex operating point (193 of 318, 36 of 189), control B recall and AUC, the Codex minus o4-mini macro F and its 113 discordant tasks, the tercile cuts and Youden J values, and the 2 forced bounces. It passed 167 of 167 gating checks and rejected 11 of 11 planted corruptions. A clean rerun from a fresh environment built from the lock file matched 730 of 730 compared fields within 1e-12.
- AMENDMENT-1: the second validator passed 227 of 227 gating checks and rejected 17 of 17 planted corruptions. It refit controls A and C from the released patches, tickets and sealed embeddings and recomputed the chance baseline and the amended gap 0.283 exactly. The stretch validator reparsed all 500 replies and passed 124 of 124 checks, rejecting 13 of 13 corruptions.
- The AMENDMENT-1 clean rerun did not match. Its reproduction, extension and AMENDMENT-1 analysis matched 1,467 of 1,468 compared fields within 1e-12, including the amended gap 0.283 and control C recall 103 of 318 computed from the sealed embeddings. The one difference is the embedding runner's exit code (killed after 600 of 642 tasks), so no embedding element was compared. Every result that uses control C rests on the sealed embeddings (results/rerun-disposition.json). A third embedding attempt is queued and had not started when this was written.

## Limits

- The ground truth is the paper's: a patch is incorrect when any SWE-bench fail-to-pass or pass-to-pass test fails. Test-passing patches that are still wrong count as correct, so some of Codex's 36 false bounces may be right calls. This study could not measure how many.
- The controls see patch and ticket size, a test-path flag, the repository and a 0.6B code embedding. A larger code model could close more of the gap; none was tried.
- With 12 uneven repository clusters, django the largest, the coverage of a percentile cluster bootstrap is unchecked. The cluster intervals here are narrower than the task-level ones, and the refit intervals differ from the conditional ones in both directions. Dropping django with scores held fixed gives the smallest sealed gap, 0.250.
- The cohort excludes a development slice of 135 tasks that was looked at before the seal; the slice's Codex gap against length alone was 0.33 and against control A 0.51.
- The 50,000-replicate bootstrap intervals were checked by the clean rerun and, in the first round, by a 2,000-replicate validator run, not by an independent implementation of the full bootstrap.
- All released bouncer decisions are the authors' outputs from one run each. The stretch shows that a small local bouncer at temperature 0.6 does not give the same decision under all 5 seeds on 21 of 100 tasks; nothing here shows what fresh runs of the paper's models would do.

## Unrun

- Fresh runs of the paper's bouncers, and the stretch bouncer on all 507 cohort tasks.
- Refitting control C inside the bootstrap, and a second embedding model.
- A clean regeneration of the code embeddings. Attempt 3 is queued through the toolkit's memory queue, run from the package folder with the toolkit on PYTHONPATH: `PRT_HEAVY_GB=10 python3 -m prt heavy -- rerun-env-a1/main/.venv/bin/python scripts/rerun_amendment1_embed_attempt3.py`
- A second sampled patch per instance.
- The UTBoost relabelling check, because its list of plausible-but-incorrect patches was not located.
- Table IV and Fig. 4 of the paper.
