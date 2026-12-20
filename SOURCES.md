# Sources

Retrieved 2026-12-09 unless noted.

## Chosen paper

- N. S. Mathews and M. Nagappan, "Is Your Automated Software Engineer Trustworthy?", arXiv 2506.17812 v1 (21 Jun 2025). https://arxiv.org/abs/2506.17812. PDF sha256 ea602fd1bebc12b982166829f52ce638a030601941f5239e3673e15d01754291 (12 pages). LaTeX source bundle https://arxiv.org/e-print/2506.17812v1. Licence: arXiv default distribution licence. Used for: the method, metrics, Tables I to IV, Figures 1 to 4, and the reported numbers to reproduce.

## Code and data of the chosen paper

- uw-swag/BouncerBench, https://github.com/uw-swag/BouncerBench, commit 94c157d7ed871852114061a064f216af67af4b7a (2025-08-11). Licence: none (no LICENSE file, and the README has no licence statement). Used for: the metric definitions in process_results.py, the dataset construction notebooks, the prompts, and the released bouncer outputs in outputs/ that are re-scored. Kept in the shared cache and private/; nothing from it is copied into public files.
- Hugging Face datasets uw-swag/input-bouncer (revision b1de5a2034f659fcb3953ddbbd332cd60d253697), uw-swag/output-bouncer (dcd79cb379cd955f50a33bc118a1e66504d3b009), uw-swag/bouncerbench-lite (8be3e7e63cb790bb743a801d672eef7f9fc25063). Licence: MIT (dataset card). Used for: the licensed copy of the benchmark tasks and labels.
- OpenAI SWE-bench Verified annotations, https://cdn.openai.com/introducing-swe-bench-verified/swe-bench-annotation-results.zip (a copy ships in the repository as data/ensembled_annotations_public.csv). Licence: not stated on the download. Used for: issue-specification and test-validity labels (Table I).
- princeton-nlp/SWE-bench on Hugging Face, revision e48e2bd1e9fecd5bbd641e9414ac59da9f2e69f6. Licence: no licence tag on the dataset card at check time. Used for: problem statements and base commits merged into the input tasks.

## Candidate for the extension

- "Are 'Solved Issues' in SWE-bench Really Solved Correctly? An Empirical Study" (PatchDiff), Zenodo record 18251378, file PatchDiff_0115.zip (59,561,728 bytes, md5 980dc88264c02765b4d313054b5a45dd), published 2026-01-14. Licence: CC-BY-4.0. Used for: a list of test-passing but behaviourally different patches, to relabel "correct" patches. Downloaded to the shared cache; md5 matches the record; sha256 bec210002314194a1970bde0e08382f3555435d89b6f1da06df1264034483d54.

## Other candidate papers (SELECTION.md)

- L. Khatib, M. Pu, B. Vasilescu, M. Nagappan, "Using Mutation-Analysis to Examine an LLM's Ability to Summarize Code", arXiv 2602.17838 v2. Replication data Zenodo 10.5281/zenodo.15549625, CC-BY-4.0.
- T. Prathifkumar, N. S. Mathews, M. Nagappan, "Does SWE-Bench-Verified Test Agent Ability or Model Memory?", arXiv 2512.10218 v2.
- L. Khatib, N. S. Mathews, M. Nagappan, "AssertFlip: Reproducing Bugs via Inversion of LLM-Generated Passing Tests", arXiv 2507.17542 v2. Code https://github.com/uw-swag/AssertFlip, Apache-2.0.
- N. S. Mathews, M. Nagappan, "Design choices made by LLM-based test generators prevent them from finding bugs", arXiv 2412.14137 v1.
- L. Khatib, N. S. Mathews, M. Nagappan, P. Nie, T. Zimmermann, "What Makes a Good Bug Report for an AI Agent?", arXiv 2607.07593 v1. Linked repository https://github.com/uw-swag/agent-bug-reports (not readable at check time).
- N. S. Mathews, M. Nagappan, "Test-Driven Development for Code Generation", arXiv 2402.13521 v2.
- F. Wang, A. Das, M. Nagappan, N. Asokan, "Functional and Secure Code Generation with Task Vectors", arXiv 2607.07881 v1. Data Zenodo 21092998, CC-BY-4.0.

## Discovery

- arXiv API author query for "Nagappan_Meiyappan" (export.arxiv.org), used to list candidate papers.
- GitHub organisation page https://github.com/orgs/uw-swag/repositories, used to find released repositories.
- University of Waterloo directory page https://cs.uwaterloo.ca/computer-science/contacts/meiyappan-mei-nagappan, used for title and affiliation.
