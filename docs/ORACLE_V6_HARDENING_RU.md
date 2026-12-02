> **Исторический документ v6.** Актуальная remediation — `FINAL_V7_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`.

# Oracle #17865 — hardening v6

Дата: 02.12.2026. Предыдущая v5-ревизия: `1307b953617f0ccb0f07a9f7f68eefca25796dda`.
Новая ревизия: tag `pr3-final-v6-20261202`.

## Что добавлено

| Область | Решение v6 | Evidence |
|---|---|---|
| Arbitrary candidate | `build_candidate.py` из Git snapshot → isolated build → v5 app | `CANDIDATE_EVALUATION_PATH.json` |
| Exact source | 945/945 blob SHA; package subtrees совпали с upstream | `SOURCE_EQUIVALENCE.json` |
| Core 0.8.0 | `medusa_external_wrapper.py`, per-obligation JSON | `MEDUSA_EXTERNAL_ORACLE_INTEGRATION_RU.md` |
| Tamper | evaluator/build manifest mismatch → ERROR | `FINAL_ORACLE_EXECUTION_RESULTS.json` |
| Host identity | BLOCKED_EXTERNAL; exact owner commands | `ISOLATION_EVIDENCE.json` |

## Exact-source controls

Baseline `BASELINE_NEGATIVE_CONFIRMED`, positive `CANDIDATE_PASS`,
mutants `MUTANT_REJECTED`; все `child_rc=0`, `COMPLETED`.

## Ограничения

- full monorepo tree `ab48769a` не пересобирался; exact — два package subtrees;
- host identity `false` (BLOCKED_EXTERNAL);
- in-band emulation residual; `UNTRUSTED_MODEL_EXECUTION_READY=false`;
- Core 0.8.0 — research scope, production trust не заявляется;
- `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.
