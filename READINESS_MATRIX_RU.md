# Readiness matrix — Medusa #17865 control (v9)

**Вердикт:** `REJECTED_AS_HARD` для hard-корпуса; контрольный кандидат —
`CALIBRATION_CONTROL` / `ISSUE_DERIVED_ADAPTED_TASK`.
**Hard candidate:** нет. **Calibration control:** да.
**READY_FOR_AB:** false. **MAIN_AB_AUTHORIZED:** false. **production_trust:** false.
**Финальная ревизия v9:** git tag `pr3-final-v9-20261202`; предыдущая reviewed-ревизия v8 —
`f064267d6667d6034977bc1a015715319f77404f`.
**Core baseline:** `Davidmasle/sdvg` `b12ba8e1…` / `sdvg-core-v0.8.0`.

Полная машиночитаемая версия — `FINAL_READINESS_MATRIX.json`.
Историческая v3-матрица сохранена; v4/v5 remediation — historical.

## Статусы v9

| Статус | Значение |
|---|---|
| `PROCESS_SEPARATION_IMPLEMENTED` | **true** |
| `HOST_IDENTITY_ISOLATION_VERIFIED` | **false — BLOCKED_EXTERNAL** |
| `COMBINED_FORGERY_REJECTED` | **true** (out-of-band/DB-only; in-band residual) |
| `ARBITRARY_CANDIDATE_PATH_IMPLEMENTED` | **true** |
| `EXACT_SOURCE_TREE_VERIFIED` | **true** для двух package subtrees |
| `CORE_0.8.0_CONTRACT_IMPLEMENTED` | **true** |
| `EVALUATOR_TAMPER_REJECTED` | **true** |
| `BUILD_ESCAPE_REJECTED` | **true** (6/6; bwrap, source audit, controller tsconfig, fsmonitor off) |
| `DB_ISOLATION_VERIFIED` | **true** (8/8; per-run PG network none, scram, app role only) |
| `EVIDENCE_INTEGRITY_VERIFIED` | **true** (shipped build-escape 6/6, schema /8) |
| `REAL_BASELINE_VERIFIED` | **true** |
| `REAL_POSITIVE_VERIFIED` | **true** |
| `REAL_MUTANTS_REJECTED` | **true** |
| `UNTRUSTED_MODEL_EXECUTION_READY` | **false** |
| `TRUSTED_REVISION_CALIBRATION_READY` | true |

## Q01–Q10

| Gate | Статус | Причина |
|---|---|---|
| Q01 REAL_ISSUE | PASS | Issue открыт, source подтверждает дефект. |
| Q02 SNAPSHOT_PINNED | PASS | `9ae9e32` / `ab48769a`; exact package subtrees verified; core MIT. |
| Q03 NO_READY_SOLUTION | FAIL | Публичный issue содержит near-copyable рецепт. |
| Q04 MULTI_OBLIGATION | PASS | Четыре наблюдаемых семейства; обязательства утверждены. |
| Q05 ORACLE_FEASIBLE | PASS_INDEPENDENT_V9 | Exact-source baseline/positive/mutants; arbitrary candidate path; Core per-obligation wrapper. |
| Q06 ENV_FEASIBLE | PASS | Focused 2.23.0 dependency closure; cgroup 12G peak 356.6 MiB; AS 32GiB. |
| Q07 FAIR_INPUT | APPROVED_OBLIGATIONS_PENDING_SCORED_ARM | Обязательства утверждены; scored arm не авторизован. |
| Q08 RISK_AND_LICENSE | PASS | Core MIT на `9ae9e32`; Enterprise не включены. |
| Q09 MODEL_NOVELTY | UNKNOWN | Upstream fix нет; training exposure недоказуема. |
| Q10 INDEPENDENT_CHECK | HISTORICAL_PASS_CURRENT_PENDING | Независимый acceptance v6 запускается отдельным reviewer. |

## H01–H08

| Gate | Статус | Причина |
|---|---|---|
| H01 NEW_BEHAVIOR_MISSING | PASS | Нет lock, delete безусловный. |
| H02 INDEPENDENT_OBLIGATIONS | PASS | Четыре семейства; обязательства утверждены. |
| H03 NO_TRIVIAL_REVERT_OR_COPY | FAIL | Публичный рецепт. |
| H04 NONTRIVIAL_REASONING | FAIL | Решения = параметры существующего primitive. |
| H05 DISCRIMINATIVE_ORACLE_POSSIBLE | PASS_INDEPENDENT_V9 | Process-separated app; command-scoped relay; per-obligation Core wrapper. |
| H06 FAIR_NONLEAKING_TASK | APPROVED_OBLIGATIONS_PENDING_SCORED_ARM | Обязательства утверждены; scored arm withheld. |
| H07 COST_AND_RUNNABILITY | PARTIAL_PASS | Focused runtime PASS; full Docker 20 GiB `NOT_MET`. |
| H08 INDEPENDENT_CHALLENGE | FAIL | Задача medium/механическая, не hard. |

## Инфраструктура и evidence

| Аспект | Статус |
|---|---|
| Source re-pin | PASS |
| License scope (core MIT) | PASS |
| Exact source package subtrees | PASS: 941/941 blobs; payment `2db3618a…`, core-flows `10ebed8f…` |
| Full monorepo tree rebuild | NOT_RUN; exact — два package subtrees |
| Arbitrary candidate path | PASS: Git snapshot → `build_candidate.py` → isolated build → verdict |
| Harness tests | **PASS 34/34** |
| Payment suite | 65 PASS / 1 FAIL (upstream contradiction; 66/66 не заявляется) |
| Workflow suite | 35 PASS / 0 FAIL / 4 upstream skip |
| Baseline | `BASELINE_NEGATIVE_CONFIRMED`, child_rc=0, COMPLETED |
| Positive | `CANDIDATE_PASS`, child_rc=0, COMPLETED |
| Mutants | `MUTANT_REJECTED` (db-only, no-recovery), child_rc=0, COMPLETED |
| Core 0.8.0 wrapper | per-obligation JSON; positive 5/5 PASS |
| Evaluator tamper | ERROR (manifest mismatch) |
| Build tamper | ERROR (manifest mismatch) |
| Combined forgery | `FABRICATION_REJECTED` (out-of-band/DB-only) |
| Execution gate | **13/13** PASS |
| Build escape controls | **6/6** PASS (symlink, outDir, package.json, fsmonitor) |
| Direct package control | **2/2** PASS (dist + root symlink) |
| DB isolation control | **8/8** PASS (per-run PG, network none, scram, app role only) |
| Real v5 mount control | **9/9** PASS (no supervisor/observer/wrapper) |
| Protocol controls | **20/20** PASS |
| Isolation controls | **21/21** PASS |
| Symlink escape | **8/8** PASS |
| Candidate process probe | no observer socket/state/capabilities |
| Host identity | **BLOCKED_EXTERNAL**: same host UID 1000; uidmap/dedicated user required |
| Reviewer F1 (build host read/write) | **CLOSED** (bwrap build, source audit, controller tsconfig, safe_export) |
| Reviewer F2 (evaluator source in mount) | **CLOSED** (narrow /app, real-mount 9/9) |
| Reviewer F3 (DB superuser trust) | **CLOSED** (per-run PG, scram, app-role-only, DB 8/8) |
| Reviewer R7 (evidence provenance) | **CLOSED** (shipped 6/6, evidence regenerated) |
| Reviewer R1b (root symlink) | **CLOSED** (root lstat; direct 2/2) |
| In-band emulation | residual documented; `UNTRUSTED_MODEL_EXECUTION_READY=false` |
| Full Docker 20 GiB | `NOT_MET` |
| READY_FOR_AB / MAIN_AB_AUTHORIZED | false / false |

## Блокеры

1. **Host identity:** same host UID; нужен setuid `newuidmap`/`newgidmap` или
   dedicated user/VM. Точные команды — в `ISOLATION_EVIDENCE.json`.
2. **In-band emulation:** candidate, выполняющий команды supervisor’а, может
   эмулировать ожидаемое поведение для этих команд; для различения нужен
   более глубокий module sandbox.
3. **Exact full monorepo tree:** не пересобирался; exact — два package subtrees.
4. Full Docker/20 GiB `NOT_MET`.
5. Historical evaluator research disclosed; history rewrite не выполнялся.
6. Scored arm / main A/B / coding models не запускались.
7. #17865 не переоткрывается; Split Payments не реализовывался.

## Решения владельца

1. Сохранять `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.
2. Установить `uidmap`, создать `sdvg-candidate`, запустить v5/v6 с
   `ORACLE_CANDIDATE_WRAPPER` и подтвердить host identity.
3. Не запускать untrusted model candidates до закрытия host identity и
   in-band residual.
4. При необходимости exact full-tree прогона — пересобрать monorepo `ab48769a`.
