# Ideas

## Candidates

1. Relabel test-passing patches with PatchDiff's manual labels (Zenodo 18251378) and count how many false bounces were correct rejections. Checked on 2026-12-09: 11 of 237 test-passing sampled patches match a PatchDiff patch text exactly and 1 of 11 is labelled incorrect, so it cannot move a false-bounce rate of 40 out of 237. Dropped. UTBoost's released list was not located: an arXiv API query for "UTBoost" returned no entry, and no further search fitted the time box.
2. Model-free control at a matched false-bounce rate: fit a size-only rule (patch characters, added and removed lines, files, hunks, whether a test file is touched, ticket words, repository) and compare its recall on incorrect patches with each bouncer's recall at the bouncer's own false-bounce rate. Needs only the released labels and the patch texts. Chosen.
3. Repository-cluster intervals for the Table III ordering (Codex minus o4-mini macro F). Cheap and needed, but it puts a margin on a known number rather than adding a finding. Kept as a secondary measure.
4. False bounces split by the test-validity label (0 vs 1). Label 1 means the tests may reject some unusual valid solutions, which bears on incorrect patches, not on test-passing ones, so the mechanism does not match the question. Dropped.
5. Agreement across the 6 bouncers as a label-free estimate of test-passing wrong patches (a latent-class model with the tests as a seventh rater). Codex and the o4-mini bouncer share a base model, so their errors are correlated and the model would not be identified without an assumption I cannot check. Dropped.
6. Fresh local rerun of the Gemma3 27B output bouncer on a slice, with a second sampled patch per instance, to measure how much the benchmark score moves with the sampling seed. Feasible on this laptop but several hours for a useful slice; outside this package's budget. Listed as unrun in PROTOCOL.md.

## Novelty check

About 10 minutes on 2026-12-09, arXiv API and OpenAlex search, abstracts read:

- "More Effort or a Different Model? How AI Code Reviewers Handle Plausible-but-Wrong Patches", arXiv 2611.33639 (https://arxiv.org/abs/2611.33639). 1,800 reviews of 90 Django patches by 20 reviewer settings. Studies effort level and model family; the abstract reports no size-matched control.
- "Abstain and Validate: A Dual-LLM Policy for Reducing Noise in Agentic Program Repair", DOI 10.1145/3786583.3786858 (OpenAlex W4415981938). Title and venue record only; its abstract was not read in this check.
- "Does Pass Rate Tell the Whole Story? Evaluating Design Constraint Compliance in LLM-based Issue Resolution", arXiv 2604.05955 (https://arxiv.org/abs/2604.05955). Shows test-based correctness overstates patch quality; it does not evaluate bouncers.
- "Understanding Automated Program Repair Agents Through the Lens of Traceability", arXiv 2506.08311 (https://arxiv.org/abs/2506.08311). Reports verbose, overfitted patches that pass tests, which supports a size effect but does not measure one against a reviewer.
- "Are 'Solved Issues' in SWE-bench Really Solved Correctly? An Empirical Study" (PatchDiff), Zenodo 18251378. Test-passing patches that behave differently from the reference; used for candidate 1.
- The BouncerBench paper itself (Section V-B, Fig. 3): rates by length bin, no matched control.
- OpenAlex lists the IEEE DataPort record of BouncerBench (DOI 10.21227/k8q7-kt20) with 0 citations. Citations of the arXiv paper were not enumerated.

## Chosen hypothesis

Mechanism: a bouncer that judges correctness should separate correct from incorrect patches of the same size, while a bouncer that only reacts to size should do no better than a size rule tuned to bounce the same share of correct patches.

Hypothesis: on the held-out cohort (output tasks outside the development slice), Codex CLI's recall on incorrect patches exceeds the better of two model-free controls (a cross-fitted logistic rule on size features plus repository, and patch length alone) at Codex's own false-bounce rate.

Outcomes that can be told apart, with a repository-cluster 95% interval on the gap: above zero (signal beyond size), inside plus or minus 5 points (tie with a size rule), below zero (size rule better), or inconclusive. Secondary: the same gap for all 6 bouncers, the true-minus-false bounce rate within patch-length terciles, and the Codex minus o4-mini macro F gap with its interval.

This ties to a broader question, when an estimate is reliable enough to act on and when a system should fall back: a bounce is the fallback decision, and the test asks whether that decision uses the patch's content or a proxy anyone could compute.

## Novelty search, 16 December 2026 (after the results)

This search ran after the study's results existed, so it did not inform the choice of hypothesis; it tests whether the main result is already known. Routes: arXiv API abstracts, OpenAlex search without a key, and an Exa web search (5 queries) with one fetch of 5 arXiv pages to read how citing works use BouncerBench. Semantic Scholar's citation endpoint returned HTTP 429, and OpenAlex does not index the arXiv version separately (its IEEE DataPort record shows 0 citations), so citing works were found by full-text search and the list may be incomplete.

The 10 closest papers, closest first. The question asked of each: does it compare an LLM patch checker with a size or surface-feature control at a matched false-positive rate, on BouncerBench or on any patch set?

1. "Do Specialist Agents Help Code Verifiers? An Execution-Grounded Re-Evaluation of Multi-Agent Code Verification", arXiv 2511.16708 v4. On 300 SWE-bench Verified agent patches it reports single-feature baselines: patch length alone AUC 0.52, changed lines 0.50, agent identity 0.55, against 0.89 for a single LLM judge, with task-cluster bootstrap intervals. Closest in method. It reports AUC only, not recall at the judge's own false-positive rate against a fitted size rule, and it does not use BouncerBench.
2. "Counting Tokens, Not Bugs: Length Confounding and Budget Infeasibility in LLM-Based Vulnerability Detection Evaluation", Zenodo record 24240432 (abstract and opening section read). Token count alone reaches AUROC 0.825, above a 7B code LLM at 0.684, and length balancing removes most of the fine-tuned encoders' advantage. Same idea in a different task (vulnerability detection), with no patch checker.
3. "More Effort or a Different Model? How AI Code Reviewers Handle Plausible-but-Wrong Patches", arXiv 2611.33639 v2. 1,800 reviews of 90 Django patches by 20 reviewer settings; reports acceptance of wrong patches and rejection of correct ones per setting. The abstract reports no size control.
4. "Frozen Judges, Moving Agents: Version-Dependent LLM-Judge Error and the Limits of Judge-Assisted Agent Evaluation", arXiv 2609.34198 v2. LLM judges on 35 SWE-bench Verified submissions; false acceptance of failed patches rises with agent capability, conditional on task and execution outcome. The abstract reports no size control.
5. "How Reliable Is LLM-as-Judge for Patch Correctness Assessment? An Empirical Study", ESEM 2026 (LIPIcs). 326 paired Defects4J patches; GPT-4o accuracy 77.3% at a false-positive rate of 17.2%; the paired design controls bug-level confounds, and the authors ask for explicit false-positive reporting. No size control.
6. "Unveiling Practical Shortcomings of Patch Overfitting Detection Techniques", arXiv 2603.11262 v1. Random selection matches or beats six overfitting detectors for 71% to 96% of bugs. The baseline is random, not size.
7. "Abstain and Validate: A Dual-LLM Policy for Reducing Noise in Agentic Program Repair", ICSE SEIP 2026, DOI 10.1145/3786583.3786858. Cites BouncerBench as concurrent work matching its abstention and validation policies, in an industrial setting. Only the citing passage and the abstract were read.
8. "Towards a Human-in-the-Loop Framework for Reliable Patch Evaluation Using an LLM-as-a-Judge", arXiv 2511.10865 v1. Rubric-guided LLM judge on sanitizer-bug patches: recall 0.93, precision 0.65 on the full set. No size control.
9. "Don't Judge Code by Its Cover: Exploring Biases in LLM Judges for Code Evaluation", Findings of EACL 2026. Adding dummy functions lengthens code and shifts judge accuracy (at 8 dummy functions, accuracy on correct code rises from 79.67 to 89.33 and on incorrect code falls from 63.50 to 46.65). A perturbation test of length bias, not a matched-rate control.
10. "Refine After Generation: Toward Correct and Concise Patches in LLM-based Program Repair", arXiv 2608.13292 v1. Across 28 approaches on SWE-bench Verified, even successful patches are larger than developer patches (median +121.78% total changes). Patch size as a property of agents, not of checkers.

Also screened by abstract: "Bias in the Loop: Auditing LLM-as-a-Judge for Software Engineering" (arXiv 2604.16790), "Task Abstention for Large Language Models in Code Generation" (arXiv 2605.17029), "Comparing Developer and LLM Biases in Code Evaluation" (arXiv 2603.24586). None has a size control at a matched rate.

Citing works of BouncerBench found (4): item 7; "Trustworthiness of Coding Agents: A Software Development Lifecycle-Oriented Survey" (arXiv 2612.11858 v2), which lists it among trust benchmarks; "Don't Start What You Can't Finish: A Counterfactual Audit of Support-State Triage in LLM Agents" (arXiv 2604.16752 v1), which cites it as evidence that code agents fail to abstain; and "The Partial Testimony of Logs" (arXiv 2605.01311 v1), which draws candidate patches from BouncerBench's public patch pool for a different estimator. None re-analyses BouncerBench's bouncer decisions.

Result: comparing a checker with a length baseline is known (items 1 and 2), and the paper itself notes that its bouncers struggle with longer patches (Fig. 3 and the Table IV discussion). Not found in these 10 papers, the 3 screened ones or the 4 citing works: BouncerBench's bouncers compared with a size, repository or code-embedding control at each bouncer's own false-bounce rate, with a repository-cluster interval on the gap. That is the part of this study that is new, as far as this search reaches.
