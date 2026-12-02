> **Исторический документ v5.** Актуальная remediation — `FINAL_V6_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`.

# Oracle #17865 — hardening v5

Дата: 02.12.2026. Предыдущая v4-ревизия: `33dc036f9529edab960f4a976db92514e98c19f0`.
Новая ревизия: tag `pr3-final-v5-20261201`.

## Что изменено относительно v4

| Область | Решение v5 | Evidence |
|---|---|---|
| Candidate execution | Отдельный bwrap-процесс Medusa app; supervisor/observer вне него | `ISOLATION_EVIDENCE.json` |
| Provider path | Command-scoped relay; candidate не имеет observer socket и capability | `COMBINED_FORGERY_CONTROL.json` |
| Scenario admin | Только supervisor; `arm`/`mark_stale`/`fail_next` вне child | protocol controls 20/20 |
| DB | app role — owner только эфемерной БД; evaluator — SELECT-only | real runs |
| OOM | `prlimit --as` 16 GiB → 32 GiB; cgroup 12 GiB peak 356.6 MiB | OOM experiment |
| Real controls | baseline negative, positive, both mutants, `child_rc=0`, COMPLETED | `FINAL_ORACLE_EXECUTION_RESULTS.json` |

## Статусы

- `PROCESS_SEPARATION_IMPLEMENTED=true`.
- `HOST_IDENTITY_ISOLATION_VERIFIED=false` (BLOCKED_EXTERNAL; exact commands).
- `COMBINED_FORGERY_REJECTED=true` (out-of-band/DB-only; in-band residual).
- `REAL_BASELINE_VERIFIED=true`, `REAL_POSITIVE_VERIFIED=true`,
  `REAL_MUTANTS_REJECTED=true` (2.23.0 release reconstruction).
- `UNTRUSTED_MODEL_EXECUTION_READY=false`.
- `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

## Проверки

- Protocol 20/20; isolation 21/21; execution gate 13/13; symlink 8/8.
- Combined forgery: `FABRICATION_REJECTED`.
- Harness 34/34; public confidentiality 3/3.
- Payment 65/66 сохранён; workflow 35/0/4.

## Ограничения

- same host UID; separate host identity не реализована;
- in-band emulation residual (candidate executing issued commands);
- published 2.23.0 release, exact monorepo tree not rebuilt;
- full Docker/20 GiB gate `NOT_MET`.
