# Paper selection

Checked 2026-12-09. Candidates are papers from 2023 on with Meiyappan Nagappan as an author, found through the arXiv author query and the lab GitHub organisation (github.com/uw-swag). Affiliations are taken from each paper's own author block. Licences were read from the LICENSE file in the repository or the licence field of the Zenodo or Hugging Face record.

Feasibility gate (each must pass): authorship verified, open access, released artifact, usable data licence, compute fit on a CPU-only Apple laptop with free tools and no Docker or paid API, and a scale at which the paper's effect still shows.

Substance scores: scientific value (30), centrality to the professor's current work (25), headroom for one new result (20), scale invariance (15), application and fit (10).

## 1. Is Your Automated Software Engineer Trustworthy? (BouncerBench)

- Venue and year: arXiv 2506.17812 v1, 21 Jun 2025 (only version on arXiv). The released benchmark is also titled "BouncerBench: Does Your AI Software Engineer Know When It Is Wrong?" on IEEE DataPort (title not opened on DataPort during this check).
- Authors: Noble Saji Mathews (first), Meiyappan Nagappan (second and last of 2); both University of Waterloo per the paper header.
- Open access: https://arxiv.org/abs/2506.17812 (PDF and LaTeX source).
- Code: https://github.com/uw-swag/BouncerBench at commit 94c157d7ed871852114061a064f216af67af4b7a (2025-08-11). No LICENSE file in the repository and no licence statement in the README, so the code and the released model traces stay in private/ and are cited, not copied.
- Data: Hugging Face uw-swag/input-bouncer, uw-swag/output-bouncer, uw-swag/bouncerbench-lite, all tagged MIT. The repository's outputs/ folder holds the labels and explanations of all 6 bouncer configurations on both tasks plus 3 Codex runs on agent submissions.
- Gate: authorship pass; access pass; artifact pass; data pass (MIT datasets; unlicensed traces kept private); compute pass for re-scoring released outputs (a stdlib script recomputed every Table II and Table III row in 0.56 s); rerunning the o4-mini and Codex bouncers needs paid APIs, so the bouncers themselves are not rerun; scale pass (all 642 output tasks and 1699 input tasks are scored, the paper's own scale).
- Scores: scientific value 27, centrality 25, headroom 17, scale invariance 14, fit 9. Total 92.

## 2. Using Mutation-Analysis to Examine an LLM's Ability to Summarize Code

- Venue and year: arXiv 2602.17838 v2, 2026.
- Authors: Lara Khatib and Michael Pu (equal contribution, Waterloo), Bogdan Vasilescu (Carnegie Mellon), Meiyappan Nagappan (last, Waterloo).
- Open access: https://arxiv.org/abs/2602.17838.
- Data: Zenodo 10.5281/zenodo.15549625, CC-BY-4.0, 1.6 MB, linked from the paper; its record title ("Replication Package for Examining the Limitations of GPT-4 for Code Summarization") differs from the paper title, so it may be an earlier package.
- Gate: authorship pass; access pass; artifact partial; compute partial (624 mutation and summary evaluations need fresh LLM summaries; a local Ollama model would be a different model from the paper's); scale pass at 624 evaluations.
- Scores: 24, 22, 15, 10, 9. Total 80.

## 3. Does SWE-Bench-Verified Test Agent Ability or Model Memory?

- Venue and year: arXiv 2512.10218 v2, 2025.
- Authors: Thanosan Prathifkumar (Central Peel Secondary School), Noble Saji Mathews (Waterloo), Meiyappan Nagappan (last, Waterloo).
- Open access: https://arxiv.org/abs/2512.10218.
- Code and data: no artifact link in the arXiv HTML version.
- Gate: authorship pass; access pass; artifact fail; compute fail (the study queries two Claude models).
- Scores: 22, 20, 14, 8, 8. Total 72.

## 4. AssertFlip: Reproducing Bugs via Inversion of LLM-Generated Passing Tests

- Venue and year: arXiv 2507.17542 v2, 2025.
- Authors: Lara Khatib, Noble Saji Mathews, Meiyappan Nagappan (last), all Waterloo.
- Open access: https://arxiv.org/abs/2507.17542.
- Code: https://github.com/uw-swag/AssertFlip, Apache License 2.0.
- Gate: authorship pass; access pass; artifact pass; compute fail (the headline 43.6% fail-to-pass rate on SWT-Bench-Verified needs per-task executable environments, which SWT-Bench provides as Docker images, plus LLM test generation).
- Scores: 24, 22, 14, 6, 8. Total 74.

## 5. Design choices made by LLM-based test generators prevent them from finding bugs

- Venue and year: arXiv 2412.14137 v1, 2024.
- Authors: Noble Saji Mathews, Meiyappan Nagappan (last), both Waterloo.
- Open access: https://arxiv.org/abs/2412.14137.
- Code and data: no replication link found in the arXiv HTML version; it evaluates third-party tools (Qodo Cover, CoverUp) that call hosted LLMs.
- Gate: authorship pass; access pass; artifact fail; compute fail without paid APIs.
- Scores: 21, 20, 13, 9, 7. Total 70.

## 6. What Makes a Good Bug Report for an AI Agent?

- Venue and year: arXiv 2607.07593 v1, 2026.
- Authors: Lara Khatib, Noble Saji Mathews, Meiyappan Nagappan, Pengyu Nie (all Waterloo), Thomas Zimmermann (University of California, Irvine).
- Open access: https://arxiv.org/abs/2607.07593.
- Code: linked as https://github.com/uw-swag/agent-bug-reports; the README and LICENSE paths returned HTTP 404 on 2026-12-09, so the artifact could not be read.
- Gate: authorship pass; access pass; artifact fail at check time; compute fail for the ablations (agent runs on SWE-bench Pro); the statistical model over 433 issues and 87 agents might be reproducible if the data appears.
- Scores: 25, 24, 15, 9, 9. Total 82, held back by the gate.

## 7. Test-Driven Development for Code Generation

- Venue and year: arXiv 2402.13521 v2, 2024.
- Authors: Noble Saji Mathews, Meiyappan Nagappan (last), both Waterloo.
- Open access: https://arxiv.org/abs/2402.13521.
- Code and data: no artifact link in the arXiv HTML version; benchmarks (MBPP, HumanEval) are public.
- Gate: authorship pass; access pass; artifact fail; compute partial (GPT-4 results need a paid API; Llama 3 runs could be redone locally).
- Scores: 18, 15, 12, 11, 7. Total 63.

## 8. Functional and Secure Code Generation with Task Vectors

- Venue and year: arXiv 2607.07881 v1, 2026.
- Authors: Felix Wang, Anudeep Das, Meiyappan Nagappan (Waterloo), N. Asokan (Waterloo and KTH).
- Open access: https://arxiv.org/abs/2607.07881.
- Data and code: Zenodo record 21092998, CC-BY-4.0, one 2.87 GB archive.
- Gate: authorship pass; access pass; artifact pass; compute fail at scale (task-vector arithmetic over six coding LLMs, CodeQL scoring, archive larger than the 3 GB per-package budget once unpacked).
- Scores: 23, 15, 13, 6, 7. Total 64.

## Chosen paper

Chosen: paper 1, "Is Your Automated Software Engineer Trustworthy?" (BouncerBench, arXiv 2506.17812 v1). It was fixed for this package in advance, and it also has the highest score of the 8 candidates that pass the gate.

Why it won:
- It is the only candidate whose headline numbers can be rebuilt exactly on this laptop. The repository releases each bouncer's label for every task, and the tests_status field gives each patch's ground truth, so Table II and Table III can be recomputed from released outputs with no model calls.
- The scout probe already matched every row: Codex CLI output bouncer macro F 0.690, O-Score 0.320, recall on incorrect patches 61.0%, false bounces on correct patches 16.9% (confusion counts 247 true bounces, 40 false bounces, 158 missed, 197 correct accepts over 642 tasks); o4-mini input bouncer macro F 0.592, I-Score 0.271.
- Headroom: the ground truth is test outcome. The paper labels a patch correct when all fail-to-pass and pass-to-pass tests pass, and its own Table I reports that annotators flag weak tests often. Public lists of test-passing but wrong SWE-bench patches (PatchDiff, Zenodo 18251378, CC-BY-4.0; UTBoost) could relabel some "correct" patches and show how many of the 40 Codex false bounces were right. A first check found that PatchDiff covers 3 submissions and only 10 of the 642 sampled patches come from them, so matching by submission name is too small; patch-text matching and UTBoost are still to be checked before this extension is accepted.
- Backup, if the gate fails at the design stage: paper 2 (mutation analysis of code summaries), whose CC-BY data package is 1.6 MB.

Risks named now: the BouncerBench code and traces have no licence, so nothing from them is copied into public files; the bouncers themselves are not rerun (paid APIs), so the reproduction is a released-output replay, not a fresh model run.
