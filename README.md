# BouncerBench size check

[Open the website](https://harsh-bouncerbench-size-check.dhruv249983.chatgpt.site) · [Browse the source](https://github.com/Harsh23Kashyap/bouncerbench-size-check)

**Project guide:** [Results and limitations](FINDINGS.md) · [Study plan](PROTOCOL.md) · [Website setup](website/README.md) · [Release notes](SOURCE_RELEASE_NOTES.md)

An independent study of N. S. Mathews and M. Nagappan, "Is Your Automated Software Engineer Trustworthy?" (BouncerBench, arXiv 2506.17812 v1). It re-scores the authors' released bouncer outputs, reproduces Tables II and III, and asks how much of the best output bouncer's recall a rule that sees only size could reach.

## Question

When an output bouncer rejects an agent-written SWE-bench patch, how much of its recall on incorrect patches could a rule that sees only patch size, a test-path flag, ticket length and repository reach at the same false-bounce rate?

## Finding

On 507 evaluation output tasks (318 incorrect, 189 correct, 12 repositories), Codex CLI bounced 193 of 318 incorrect patches (recall 0.607) while bouncing 36 of 189 correct ones (false-bounce rate 0.190). At that false-bounce rate the better of two sealed size controls bounced 98 of 318 (recall 0.308). That is recall 0.308 against 0.607 at Codex's false-bounce rate, against these two controls. A rule that bounces at random reaches 0.190 at that rate; above chance the control gets 0.118 and Codex 0.416.

The gap is 0.299, 95% repository-cluster bootstrap interval 0.167 to 0.381 (50,000 replicates), conditional on fixed control scores. Refitting the control gives 0.157 to 0.441 by cluster jackknife and 0.205 to 0.396 by refit bootstrap. With a code-embedding control C added (AMENDMENT-1), the best of the three controls bounces 103 of 318 (recall 0.324) and the gap is 0.283 (0.158 to 0.338 with scores held fixed; refit jackknife 0.170 to 0.396).

Controls A and C are cross-fitted on the 507 tasks (5 folds, 5 seeds), so the cohort is not independently held out from their fitting. Control B uses patch length alone, with no fitting. The controls are: A, a logistic regression on 7 surface features (patch size, a test-path flag, ticket length) plus the repository (98 of 318, AUC 0.602); control B, log patch length alone (88 of 318, AUC 0.551); control C, control A's columns plus Qwen3-Embedding-0.6B vectors of the patch and ticket (103 of 318, AUC 0.617). Each gap takes the better control in every replicate.

Limits: SWE-bench tests are the ground truth, so some of the 36 false bounces may be correct rejections; the code embeddings behind control C were not regenerated in the clean rerun (killed after 600 of 642 tasks), so control C results rest on the sealed embeddings. Full detail in FINDINGS.md and CLAIMS.md.

## What was reproduced, extended and built

- Reproduced: all 48 of 48 cells of Tables II and III, by re-scoring the released labels (separately implemented local validation). Every bouncer decision in the main result is the authors' released output.
- Extended and measured: the size-control comparison above, sealed in PROTOCOL.md before its runs, and the code-embedding control, sealed in AMENDMENT-1.md before its runs. Secondary results: o4-mini (gap 0.217 against A and B, interval 0.064 to 0.281; against A, B and C its refit jackknife interval, -0.038 to 0.441, includes 0), drop-one-repository, task-level bootstrap and patch-length terciles. A stretch check ran a local Qwen2.5-7B bouncer with 5 sampling seeds on 100 tasks; all 5 seeds agree on 79 of 100.
- Validated: the first validator got control A recall 94 of 318 before AMENDMENT-1 pinned the feature scaling; the second validator reproduced 98 of 318 and every control A value exactly (227 of 227 gating checks).
- Built: a website with the paper's scoring, the re-scored tables, the result with its checks, and an inspector for the 507 evaluation patches that exports a case card.

## Build the saved-data website

The public source includes the saved website data, claims and aggregate results. Building the site and checking an exported case card needs no model, private dataset clone or research rerun. Use Node 20.19 or later for Vite 7, plus Python 3 for the saved-data checks. From the repository root:

```sh
npm --prefix website ci
SITE_URL=https://harsh-bouncerbench-size-check.dhruv249983.chatgpt.site/ npm --prefix website run build
npm --prefix website run check
npm --prefix website run preview
```

The projection check verifies the data hash, claims and saved aggregate counts. It does not reconstruct every per-task row from upstream inputs. After downloading a case card from the inspector, run from the repository root:

```sh
python3 -B website/tools/check_export.py /absolute/path/to/case-card.json
```

## Research execution and dependencies

The original experiment runners are retained for inspection. They need a separately acquired, hash-matched BouncerBench checkout and the locked Python 3.12 dependencies. The amended experiments also need the pinned model/tokenizer files and retained embeddings; those private inputs are not supplied in this repository. See environment/README.md, scripts/README.md and validate/README.md for their requirements.

The original seals currently match their referenced public files. Keep those records unchanged. A passing seal alone does not establish that the missing inputs are installed, that a new run succeeded, or that the embeddings were regenerated. The clean embedding rerun failed after 600 of 642 tasks; its recorded failure remains part of this release.

## Evidence labels

Each claim in claims.json carries one: `separately implemented local validation` (recomputed by validate/ to within 1e-12), `clean rerun` (matched from a fresh environment, 730 of 730 fields in the first round), `released-output replay`, `actual local execution`, `authored diagnostic`. Site checks are `locally QA checked`; anything not run is `unrun`. The archived 16 December build reported 47 of 47 toolkit QA checks and a taste-gate pass. Those are historical records, not a fresh test of the current release.

## Limits

- Ground truth is the SWE-bench tests, as in the paper.
- The controls see surface features, the repository and a 0.6B code embedding; a larger code model was not tried.
- 12 uneven repository clusters, django the largest; the coverage of the percentile cluster bootstrap is unchecked. Dropping django with scores held fixed gives the smallest sealed gap, 0.250.
- In the longest third of patches, Codex CLI's Youden J interval (-0.020 to 0.426) includes 0.

## Licences and credits

Our code and text: MIT (LICENSE). Data sources and their licences: DATA_AND_LICENSES.md. Third-party code, fonts and methods: THIRD_PARTY_NOTICES.md. The BouncerBench repository (github.com/uw-swag/BouncerBench, commit 94c157d) is cited, not copied.

Built by Harsh Kashyap. An independent study of BouncerBench; not affiliated with or endorsed by its authors.

Public-copy provenance and the slider display correction are recorded in [SOURCE_RELEASE_NOTES.md](SOURCE_RELEASE_NOTES.md).

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Set `PYTHONPATH=vendor` from the repository root when running a script that imports it. This is the file-integrity helper, not the full historical toolkit CLI or its job scheduler. Research commands still require their external inputs; building the saved-data site does not.
