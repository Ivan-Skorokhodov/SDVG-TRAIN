# Oracle #17865 — hardening v9

Дата: 02.12.2026. Предыдущая v8: `f064267…`. Новая: tag `pr3-final-v9-20261202`.

## R7 closed

Shipped `run_build_escape_controls.py` is schema /8 with `FSMONITOR_DISABLED`;
evidence/v9 regenerated from the shipped evaluator: 6/6 PASS.

## R1b/R6b

Root package symlink rejected before resolve (direct 2/2); probe covers
candidate-visible observer/state paths and real-mount 9/9 proves structural absence.

## Controls

DB 8/8; build 6/6; direct 2/2; mount 9/9; protocol 20/20; isolation 21/21;
execution 13/13; symlink 8/8; combined FABRICATION_REJECTED; harness 34/34.
Baseline/positive/mutants child_rc=0, COMPLETED.

## Ограничения

host identity BLOCKED_EXTERNAL; in-band residual; full monorepo tree not rebuilt;
`READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.
