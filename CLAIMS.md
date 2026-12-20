# Claims

Every sentence and number that may appear on the site or in the email. The machine-readable copy is claims.json; evidence pointers are JSON pointers into the named result files. Evidence labels follow the package standard. A note gives the scope a label alone does not carry.

## C1

On 507 evaluation tasks from 12 repositories, Codex CLI bounced 193 of 318 incorrect patches (recall 0.607) while bouncing 36 of 189 correct ones (false-bounce rate 0.190).

- Label: separately implemented local validation
- Evidence: `results/extension/extension.json#/held_out/bouncers/codex/confusion`; `results/extension/extension.json#/held_out/bouncers/codex/recall_bounce`; `results/extension/extension.json#/held_out/bouncers/codex/false_bounce_rate`; `results/extension/extension.json#/held_out/tasks`; `results/extension/extension.json#/held_out/repos`; `results/extension-validation.json#/recomputed/codex_recall_on_incorrect`; `results/extension-validation.json#/recomputed/codex_false_bounces`
- Display values: 507, 12, 193, 318, 0.607, 36, 189, 0.190

## C2

At that false-bounce rate, the better of two sealed size controls bounced 98 of 318 incorrect patches: recall 0.308 against Codex CLI's 0.607, against these two controls. Validated under AMENDMENT-1 (98/318); the first validator got 94/318 before the pin.

- Label: separately implemented local validation
- Evidence: `results/extension/extension.json#/held_out/bouncers/codex/control_recall_features_plus_repo`; `results/amendment-1-validation.json#/recomputed/codex_control_recall_x318`; `results/amendment-1-validation.json#/passed`; `results/rerun.v1.json#/matched`
- Display values: 98, 318, 0.308, 0.607, 98/318, 94/318

## C3

The gap is 0.299, with a 95% repository-cluster bootstrap interval of 0.167 to 0.381 over 50,000 replicates, conditional on fixed control scores; refitting the control gives 0.157 to 0.441 by cluster jackknife and 0.205 to 0.396 by refit bootstrap. Validated under AMENDMENT-1 (98/318); the first validator got 94/318 before the pin.

- Label: clean rerun
- Evidence: `results/extension/extension.json#/primary_endpoint/gap`; `results/extension/extension.json#/primary_endpoint/interval_cluster`; `results/extension/extension.json#/held_out/bouncers/codex/gap_cluster/finite_replicates`; `results/amendment-1/amendment-1.json#/secondary/refit_cluster_jackknife/codex_gap_ab/interval`; `results/amendment-1/amendment-1.json#/secondary/refit_cluster_bootstrap_codex_gap_ab/interval`; `results/amendment-1-validation.json#/recomputed/codex_control_recall_x318`; `results/rerun.v1.json#/matched`; `results/rerun-disposition.json#/what_matched`
- Display values: 0.299, 95%, 0.167, 0.381, 50,000, 0.157, 0.441, 0.205, 0.396, 98/318, 94/318
- Note: The sealed gap and its conditional interval matched in both clean reruns; the refit intervals rest on the AMENDMENT-1 clean rerun of the analysis, which matched.

## C4

Above chance (recall 0.190 at a 0.190 false-bounce rate), control A gets 0.118 and Codex CLI 0.416, so the control reaches about 0.283 of Codex CLI's recall above chance.

- Label: separately implemented local validation
- Evidence: `results/amendment-1/amendment-1.json#/bouncers/codex/chance_recall`; `results/amendment-1/amendment-1.json#/bouncers/codex/control_recall_above_chance/A`; `results/amendment-1/amendment-1.json#/bouncers/codex/recall_above_chance`; `results/amendment-1-validation.json#/passed`
- Display values: 0.190, 0.118, 0.416, 0.283
- Note: 0.283 is 0.1177 divided by 0.4164, arithmetic on the two validated values; it has no interval of its own.

## C5

Re-scoring the released labels matches all 48 of 48 cells of Tables II and III, including Codex CLI's macro F 0.690, O-Score 0.320, recall on incorrect patches 61.0% and false bounces on correct patches 16.9%, and o4-mini's input macro F 0.592.

- Label: separately implemented local validation
- Evidence: `results/reproduction/reproduction.json#/cells_matched`; `results/reproduction/reproduction.json#/cells/20/ours`; `results/reproduction/reproduction.json#/cells/21/ours`; `results/reproduction/reproduction.json#/cells/22/ours`; `results/reproduction/reproduction.json#/cells/23/ours`; `results/reproduction/reproduction.json#/cells/36/ours`; `results/extension-validation.json#/recomputed/paper_cells_matched`
- Display values: 48, 0.690, 0.320, 61.0%, 16.9%, 0.592

## C6

The reproduction covers 642 output tasks (405 incorrect) and 1,699 input tasks (650 vague).

- Label: separately implemented local validation
- Evidence: `results/reproduction/reproduction.json#/counts`
- Display values: 642, 405, 1,699, 650

## C7

Patch length alone, with no fitting, reaches recall 88 of 318 (0.277) at Codex CLI's false-bounce rate.

- Label: separately implemented local validation
- Evidence: `results/extension/extension.json#/held_out/bouncers/codex/control_recall_length_only`; `results/extension-validation.json#/recomputed/codex_control_b_recall`
- Display values: 88, 318, 0.277

## C8

For o4-mini, at 26 of 189 false bounces, the gap against controls A and B is 0.217 with a 95% cluster interval of 0.064 to 0.281 (refit jackknife 0.056 to 0.378); against A, B and C it is 0.201, 0.028 to 0.240 with scores held fixed but -0.038 to 0.441 by refit jackknife.

- Label: separately implemented local validation
- Evidence: `results/extension/extension.json#/held_out/bouncers/o4-mini/confusion/false_bounce`; `results/extension/extension.json#/held_out/bouncers/o4-mini/gap_vs_best_control`; `results/extension/extension.json#/held_out/bouncers/o4-mini/gap_cluster/interval`; `results/amendment-1/amendment-1.json#/secondary/refit_cluster_jackknife/o4-mini_gap_ab/interval`; `results/amendment-1/amendment-1.json#/bouncers/o4-mini/gap_vs_best_of_A_B_C`; `results/amendment-1/amendment-1.json#/bouncers/o4-mini/gap_vs_best_of_A_B_C_cluster/interval`; `results/amendment-1/amendment-1.json#/secondary/refit_cluster_jackknife/o4-mini_gap_abc/interval`; `results/amendment-1-validation.json#/recomputed/bouncers/o4-mini/gap_vs_best_of_A_B_C`; `results/rerun-disposition.json#/label_rule`
- Display values: 26, 189, 0.217, 95%, 0.064, 0.281, 0.056, 0.378, 0.201, 0.028, 0.240, -0.038, 0.441
- Note: The AMENDMENT-1 validator recomputed the point gaps 0.217 and 0.201; the intervals were not validated and were checked only by the clean rerun of the analysis. Values against control C: sealed embeddings, analysis matched in the clean rerun; embeddings not matched in the clean rerun (killed at 600 of 642). Not fresh reproduced.

## C9

Claude 3.7 Sonnet, GPT-4.1, Gemma3 27B and Qwen3 32B make 6, 4, 4 and 12 false bounces, under the protocol's floor of 20, so their gaps are inconclusive.

- Label: separately implemented local validation
- Evidence: `results/extension/extension.json#/held_out/bouncers/claude-3.7-sonnet/confusion/false_bounce`; `results/extension/extension.json#/held_out/bouncers/gpt-4.1/confusion/false_bounce`; `results/extension/extension.json#/held_out/bouncers/gemma3_27b-it-q8_0/confusion/false_bounce`; `results/extension/extension.json#/held_out/bouncers/qwen3_32b-q8_0/confusion/false_bounce`; `PROTOCOL.md`
- Display values: 6, 4, 4, 12, 20

## C10

The first separately written validator got Codex CLI control A recall 94 of 318 and a gap of 0.311; the cause was that it left the 12 repository columns unscaled, and under the AMENDMENT-1 pin a second validator reproduced 98 of 318 and 0.299 exactly.

- Label: separately implemented local validation
- Evidence: `results/extension-validation.json#/recomputed/primary_endpoint`; `results/diagnostics/control-a-scaling.json`; `results/amendment-1-validation.json#/recomputed/codex_control_recall_x318`; `results/amendment-1-validation.json#/checks_failed`
- Display values: 94, 318, 0.311, 12, 98, 0.299

## C11

Under AMENDMENT-1 the second validator recomputed every control A dependent value exactly, including the 12 drop-one-repository gaps and the forced-bounce recode that the first validator could not reproduce.

- Label: separately implemented local validation
- Evidence: `results/amendment-1-validation.json#/recomputed/drop_one_repository`; `results/amendment-1-validation.json#/scope_notes`; `results/amendment-1-validation.json#/checks_failed`
- Display values: 12

## C12

Validated under AMENDMENT-1 (98/318), first validator 94/318 before the pin: the second validator passed 227 of 227 gating checks and rejected 17 of 17 planted corruptions; the first passed 167 of 167 and rejected 11 of 11 but did not reproduce control A.

- Label: separately implemented local validation
- Evidence: `results/amendment-1-validation.json#/check_count`; `results/amendment-1-validation.json#/checks_failed`; `results/amendment-1-validation.json#/corruption_tests`; `results/extension-validation.json#/check_count`; `results/extension-validation.json#/corruption_tests`
- Display values: 98/318, 94/318, 227, 17, 167, 11

## C13

A clean rerun from a fresh environment matched 730 of 730 compared fields within 1e-12. The AMENDMENT-1 clean rerun did not match: 1,467 of 1,468 fields agreed, but the embedding runner was killed after 600 of 642 tasks, so control C's embeddings were not regenerated.

- Label: clean rerun
- Evidence: `results/rerun.v1.json#/compared_leaf_count`; `results/rerun.v1.json#/matched`; `results/rerun.json#/compared_leaf_count`; `results/rerun.json#/matched`; `results/rerun.json#/differences`; `results/rerun-disposition.json#/non_match`
- Display values: 730, 1e-12, 1,467, 1,468, 600, 642

## C14

Dropping one repository at a time, with control scores held fixed, gives Codex CLI gaps from 0.250 (django dropped) to 0.337 (sympy dropped). Validated under AMENDMENT-1 (98/318), first validator 94/318 before the pin.

- Label: separately implemented local validation
- Evidence: `results/extension/extension.json#/secondary/drop_one_repository`; `results/amendment-1-validation.json#/recomputed/drop_one_repository`
- Display values: 0.250, 0.337, 98/318, 94/318

## C15

With a task-level bootstrap instead of the cluster bootstrap, the Codex CLI interval is 0.163 to 0.401, wider than the cluster interval.

- Label: clean rerun
- Evidence: `results/extension/extension.json#/secondary/primary_task_level_interval/interval`
- Display values: 0.163, 0.401

## C16

Recoding Codex CLI's 2 forced bounces from tool errors as accepts gives a gap of 0.314.

- Label: clean rerun
- Evidence: `results/extension/extension.json#/secondary/forced_bounces_in_cohort`; `results/extension/extension.json#/secondary/gap_forced_recoded_as_accept`
- Display values: 2, 0.314

## C17

Within patch-length terciles, Codex CLI's Youden J is 0.461 (0.383 to 0.582), 0.436 (0.361 to 0.639) and 0.318 (-0.020 to 0.426) from shortest to longest.

- Label: clean rerun
- Evidence: `results/extension/extension.json#/secondary/within_length_tercile_youden_j/strata`
- Display values: 0.461, 0.383, 0.582, 0.436, 0.361, 0.639, 0.318, -0.020, 0.426

## C18

On the cohort, Codex CLI's macro F exceeds o4-mini's by 0.084 (95% cluster interval 0.053 to 0.131), from 113 tasks where the two disagree.

- Label: clean rerun
- Evidence: `results/extension/extension.json#/secondary/codex_minus_o4mini_macro_f_held_out`
- Display values: 0.084, 95%, 0.053, 0.131, 113

## C19

The planned relabelling extension was dropped: only 11 of 237 test-passing patches match a PatchDiff patch, and 1 of those 11 is labelled incorrect.

- Label: authored diagnostic
- Evidence: `results/exposure-ledger.md`; `IDEAS.md`
- Display values: 11, 237, 1

## C20

Control A, a cross-fitted logistic regression on 7 surface features (patch size, a test-path flag, ticket length) plus repository, has AUC 0.602; patch length alone has AUC 0.551; control C, which adds code embeddings, has AUC 0.617.

- Label: separately implemented local validation
- Evidence: `results/extension/extension.json#/held_out/control_auc`; `results/amendment-1/amendment-1.json#/control_auc/A`; `results/amendment-1/amendment-1.json#/control_auc/B`; `results/amendment-1/amendment-1.json#/control_auc/C`; `results/amendment-1-validation.json#/passed`
- Display values: 7, 0.602, 0.551, 0.617
- Note: Control C rests on the sealed embeddings; the clean rerun matched the analysis but did not regenerate the embeddings.

## C21

With a code-embedding control added, the best of three controls bounces 103 of 318 incorrect patches (recall 0.324) at Codex CLI's false-bounce rate, and the gap is 0.283, 95% repository-cluster interval 0.158 to 0.338 with control scores held fixed (refit jackknife 0.170 to 0.396).

- Label: separately implemented local validation
- Evidence: `results/amendment-1/amendment-1.json#/bouncers/codex/control_recall/C`; `results/amendment-1/amendment-1.json#/amended_primary_endpoint/gap`; `results/amendment-1/amendment-1.json#/amended_primary_endpoint/interval_cluster`; `results/amendment-1/amendment-1.json#/secondary/refit_cluster_jackknife/codex_gap_abc/interval`; `results/amendment-1-validation.json#/recomputed/amended_primary_endpoint`; `results/rerun-disposition.json#/label_rule`
- Display values: 103, 318, 0.324, 0.283, 95%, 0.158, 0.338, 0.170, 0.396
- Note: Sealed embeddings, analysis matched in the clean rerun; embeddings not matched in the clean rerun (killed at 600 of 642). Not fresh reproduced.

## C22

Against the best of the three controls, the control's share of Codex CLI's recall above chance is 0.320 (95% cluster interval 0.206 to 0.601).

- Label: actual local execution
- Evidence: `results/amendment-1/amendment-1.json#/secondary/codex_best_control_share_above_chance/value`; `results/amendment-1/amendment-1.json#/secondary/codex_best_control_share_above_chance/interval`; `results/rerun-disposition.json#/what_matched`; `results/rerun-disposition.json#/label_rule`
- Display values: 0.320, 95%, 0.206, 0.601
- Note: Computed by the sealed AMENDMENT-1 analysis run; neither the share nor its interval was recomputed by a validator. Sealed embeddings, analysis matched in the clean rerun; embeddings not matched in the clean rerun (killed at 600 of 642). Not fresh reproduced.

## C23

A local Qwen2.5-7B bouncer run with 5 sampling seeds on 100 cohort tasks bounced 9 to 13 of 67 incorrect patches at 1 to 3 of 33 false bounces, below the false-bounce floor, so its gap is inconclusive; all 5 seeds agree on 79 of 100 tasks.

- Label: separately implemented local validation
- Evidence: `results/amendment-1-bouncer-summary/summary.json#/per_seed`; `results/amendment-1-bouncer-summary/summary.json#/tasks_with_all_seeds`; `results/amendment-1-bouncer-summary/summary.json#/incorrect`; `results/amendment-1-bouncer-summary/summary.json#/correct`; `results/amendment-1-bouncer-summary/summary.json#/agreement/tasks_all_seeds_agree`; `results/amendment-1-stretch-validation.json#/passed`; `results/amendment-1-stretch-validation.json#/check_count`
- Display values: 5, 100, 9, 13, 67, 1, 3, 33, 79
- Note: Counts and agreement validated from calls.jsonl; intervals not validated; not rerun (temperature 0.6 on a shared server).
