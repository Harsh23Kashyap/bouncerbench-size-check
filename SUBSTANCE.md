# Substance

## What an expert learns

On 507 BouncerBench evaluation patches, at Codex CLI's false-bounce rate of 36 of 189, Codex CLI's recall on incorrect patches is 0.607 against 0.308 for the better of two fitted size controls (0.416 against 0.118 above chance), and the gap of 0.299 (95% repository-cluster interval 0.167 to 0.381, conditional on fixed control scores; 0.157 to 0.441 when the control is refit by jackknife) narrows only to 0.283 (0.158 to 0.338) when a code-embedding control is added.

## Strongest objection

The controls are weak by construction, so beating them shows that Codex CLI uses more than size, not that it judges correctness well. The package answers part of this: a control that reads the code through 0.6B embeddings reaches 103 of 318 against 98 of 318 for the size control, so the gap moves from 0.299 to 0.283 and its lower bound stays above 0. It does not answer it fully: a larger code model was not tried, and the embeddings behind control C were not regenerated in the clean rerun (killed after 600 of 642 tasks). Two further points cut against the headline. The ground truth is the SWE-bench tests, so some of Codex CLI's 36 false bounces may be correct rejections of test-passing wrong patches, which this study could not count. And for o4-mini the verdict against all three controls holds only with control scores held fixed (refit jackknife -0.038 to 0.441).

## Auditor verdict

Accept (re-audit 16 Dec after fix round 2, by a reviewer who did not build this package). The work is not thin: my own script re-scores the Table III Codex CLI row from the released files to 247, 158, 40 and 197 (recall 0.610, false bounces 0.169), and the shipped per-task scores give control A 98 of 318 at Codex CLI's 36 of 189 false bounces, so the gap of 0.299 recomputes. The earlier blockers are closed: C8 and C22 now carry labels that the rerun disposition allows, and the 10-paper novelty search is in IDEAS.md. Still unrun, and labelled as such: the clean regeneration of control C's embeddings (attempt 3 waiting in prt heavy for memory). No claim that uses control C says "clean rerun".
