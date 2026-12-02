# Oracle #17865 — hardening v8

Дата: 02.12.2026. Предыдущая v7: `f7cd2f9…`. Новая: tag `pr3-final-v8-20261202`.

## F3 closed

Per-run PostgreSQL container: `--network none`, `scram-sha-256`, app role only;
postgres/eval passwords только у supervisor; PUBLIC CONNECT на postgres/template1
отозван; `COPY TO PROGRAM` запрещён. DB isolation control 8/8.

## Residuals

R1 safe_export direct package 1/1; R2 fsmonitor 6/6; R3 baseline package.json;
R4 type-only tsc documented; R5 evidence SHA; R6 real-mount 9/9.

## Exact-source controls

Baseline `BASELINE_NEGATIVE_CONFIRMED`, positive `CANDIDATE_PASS`, mutants
`MUTANT_REJECTED`; `child_rc=0`, `COMPLETED`.

## Ограничения

host identity BLOCKED_EXTERNAL; in-band emulation residual; full monorepo tree
не пересобирался; `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.
