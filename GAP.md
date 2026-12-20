# Gap

Paper: N. S. Mathews and M. Nagappan, "Is Your Automated Software Engineer Trustworthy?", arXiv 2506.17812 v1 (BouncerBench).

## Demonstrated

- On 1,699 SWE-bench tickets with OpenAI's specification labels (650 vague), no input bouncer catches more than 26.8% of the vague tickets (o4-mini; Table II).
- On 642 agent-written patches, one per instance (405 fail at least one SWE-bench test), the best output bouncer, Codex CLI on o4-mini, catches 61.0% of the incorrect patches and bounces 16.9% of the 237 correct ones (Table III). The five single-call bouncers catch between 3.2% and 46.2%.
- Assumptions: a patch is correct exactly when every fail-to-pass and pass-to-pass test passes; instances with weak tests (test-validity labels 2 and 3) or other major issues are removed; each model runs once with fixed prompts; no intervals are reported.
- Fig. 3 bins the patches by length (at most 1,000 characters: 250 patches; 1,001 to 2,500: 200; over 2,500: 192) and shows that both the true-bounce rate and the false-bounce rate rise with length. The share of incorrect patches rises with length too (58.8% for the shortest, 69.3% for the longest).

## Reproducible here

- Every bouncer label is released in outputs/ of github.com/uw-swag/BouncerBench at commit 94c157d, so Tables II and III can be recomputed exactly on a CPU without calling any model. The reader-stage probe (authored diagnostic) matched all 48 cells; this package's own scorer matched scikit-learn on a development slice of 135 output and 329 input tasks.
- Not reproducible here: fresh bouncer runs. o4-mini, GPT-4.1, Claude 3.7 Sonnet and Codex CLI need paid APIs. Qwen3 32B and Gemma3 27B at q8_0 would fit in 48 GB, but at the paper's 4,000-token limit a full output run is many hours per model.

## Weakness

- Fig. 3 leaves one question open: when a bouncer rejects a long patch, is it judging the code, or only reacting to size? Long patches are more often wrong and are bounced more often, so part of the recall in Table III could come from a size rule that needs no model. The paper compares bouncers with each other and with chance (macro F, O-Score), but not with a model-free rule at the same false-bounce rate.
- There are no confidence intervals, and the tasks cluster by repository: django supplies 286 of the 642 output tasks, and the 12 repositories range from 1 to 286 tasks.
- 2 of the 642 Codex output labels are forced bounces written after a tool error, not model judgements.
- Ground truth is the SWE-bench tests. A test-passing wrong patch counts as correct, so some false bounces may be correct rejections. The reader stage planned to test this with PatchDiff's labels, but only 11 of the 237 test-passing patches match a PatchDiff patch text and only 1 of those 11 carries a PatchDiff "incorrect" label, too few to move the false-bounce rate (results/exposure-ledger.md).

## Prior work

- The paper's own Fig. 3 reports rates by length bin but no length-matched comparison (Section V-B).
- The later papers in the IDEAS.md novelty check study AI reviewers on plausible-but-wrong patches, test-based correctness and reviewer abstention. None of those abstracts reports a size control at a matched false-bounce rate. The first check took about 10 minutes and read abstracts only, so it was a screen.
- A 10-paper novelty search on 16 December 2026, after the results (IDEAS.md), found length baselines for LLM code verifiers (AUC only, on SWE-bench Verified patches) and for vulnerability detectors, and 4 works citing BouncerBench, none of which re-analyses its bouncer decisions. No paper found compares BouncerBench's bouncers with a size or embedding control at each bouncer's own false-bounce rate. The citation list may be incomplete (one citation API refused the request).

## Outcomes

- Useful: the gap between Codex's recall and the best model-free control's recall, at Codex's own false-bounce rate, has a repository-cluster 95% interval above zero. That says how much of the recall a size rule cannot explain. A gap near the full 61% would mean size explains almost nothing; a small but positive gap would mean most of the reported recall is reachable without a model.
- Tie: the interval lies inside plus or minus 5 percentage points. The bouncer would then add nothing a size rule cannot match at that operating point.
- Failure of the hypothesis: the interval lies below zero (the control beats the bouncer).
- Inconclusive: the interval crosses zero and is wider than the margin.
