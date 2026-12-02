> **Исторический документ v7.** Актуальная remediation — `FINAL_V8_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`.

# Oracle #17865 — hardening v7

Дата: 02.12.2026. Предыдущая v6.1: `6d076f7…`. Новая: tag `pr3-final-v7-20261202`.

## Исправлено по findings reviewer

- F1: build внутри bwrap; source audit; controller tsconfig; safe_export dist;
  trusted package.json; build-escape 5/5.
- F2: narrow `/app` runtime; supervisor/observer/wrapper не монтируются;
  real-mount control 9/9; probe по фактическим путям.

## Exact-source controls

Baseline `BASELINE_NEGATIVE_CONFIRMED`, positive `CANDIDATE_PASS`, mutants
`MUTANT_REJECTED`; все `child_rc=0`, `COMPLETED`.

## Core wrapper

`medusa_external_wrapper.py`, evaluator manifest
`6eb94a1a2f3dd62b09b59dec0c343027d3f3769bd2398a8758dfe150a99cfa49`;
per-obligation PASS/FAIL; tamper -> ERROR.

## Ограничения

host identity BLOCKED_EXTERNAL; in-band emulation residual; full tree не
пересобирался; `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.
