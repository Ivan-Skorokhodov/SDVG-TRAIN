# Readiness matrix — Medusa #17865 control (v4)

**Вердикт:** `REJECTED_AS_HARD` для hard-корпуса; контрольный кандидат —
`CALIBRATION_CONTROL` / `ISSUE_DERIVED_ADAPTED_TASK`.
**Hard candidate:** нет. **Calibration control:** да.
**READY_FOR_AB:** false. **MAIN_AB_AUTHORIZED:** false. **production_trust:** false.
**Финальная ревизия v4:** git tag `pr3-final-v4-20261201`; предыдущий reviewed
head v3 — `33c7427d656bb8651324ee6d84b6f708ee770346`.

Полная машиночитаемая версия — `FINAL_READINESS_MATRIX.json`.
Историческая v3-матрица сохранена в `evidence/final-readiness-matrix-v3-20261201.json`.

## Q01–Q10

| Gate | Статус | Причина |
|---|---|---|
| Q01 REAL_ISSUE | PASS | Issue открыт, source подтверждает дефект. |
| Q02 SNAPSHOT_PINNED | PASS | `9ae9e32` / `ab48769a`; core MIT; v4 controls исполнены. |
| Q03 NO_READY_SOLUTION | FAIL | Публичный issue содержит near-copyable рецепт. |
| Q04 MULTI_OBLIGATION | PASS | Четыре наблюдаемых семейства; обязательства утверждены и подтверждены. |
| Q05 ORACLE_FEASIBLE | PASS_INDEPENDENT_V4 | v3 baseline/positive/mutants сохранены; v4 execution gate 13/13, protocol 20/20, symlink 8/8; positive rerun на Medusa NOT_RUN. |
| Q06 ENV_FEASIBLE | PASS | Focused native и Oracle исполнены; cgroup/namespace boundary; v4 controls. |
| Q07 FAIR_INPUT | APPROVED_OBLIGATIONS_PENDING_SCORED_ARM | Обязательства уже утверждены; scored arm не авторизован. |
| Q08 RISK_AND_LICENSE | PASS | Core MIT на `9ae9e32`; Enterprise modules не включены. |
| Q09 MODEL_NOVELTY | UNKNOWN | Upstream fix нет; training exposure недоказуема. |
| Q10 INDEPENDENT_CHECK | HISTORICAL_PASS_CURRENT_PENDING | Аудит 30.11 — historical `542caefc`; независимый acceptance v4 не выполнялся. |

## H01–H08

| Gate | Статус | Причина |
|---|---|---|
| H01 NEW_BEHAVIOR_MISSING | PASS | Нет lock, delete безусловный. |
| H02 INDEPENDENT_OBLIGATIONS | PASS | Четыре семейства; обязательства утверждены. |
| H03 NO_TRIVIAL_REVERT_OR_COPY | FAIL | Публичный рецепт. |
| H04 NONTRIVIAL_REASONING | FAIL | Решения = параметры существующего primitive. |
| H05 DISCRIMINATIVE_ORACLE_POSSIBLE | PASS_INDEPENDENT_V4 | Protocol v4: нет `record`; admin/provider split; verdict = events + evaluator-side DB; combined forgery residual для untrusted. |
| H06 FAIR_NONLEAKING_TASK | APPROVED_OBLIGATIONS_PENDING_SCORED_ARM | Обязательства утверждены; scored arm withheld. |
| H07 COST_AND_RUNNABILITY | PARTIAL_PASS | Focused runtime PASS; full Docker 20 GiB gate `NOT_MET`. |
| H08 INDEPENDENT_CHALLENGE | FAIL | Задача medium/механическая, не hard. |

## Инфраструктура и evidence

| Аспект | Статус |
|---|---|
| Source re-pin | PASS |
| License scope (core MIT) | PASS |
| Fixture refs / patches | PASS, Git diff config pinned |
| Harness tests | **PASS 34/34** (ранее встречались 27/30/32 — historical) |
| Payment suite | 65 PASS / 1 FAIL (upstream test/source contradiction; 66/66 не заявляется) |
| Workflow suite | 35 PASS / 0 FAIL / 4 upstream skip |
| Baseline repro | `BASELINE_NEGATIVE_CONFIRMED` (v3 evidence retained) |
| Positive control | v3 `CANDIDATE_PASS` 5/5; **v4 positive rerun `NOT_RUN`**; v3 shape reclassified `NOT_VERIFIED` из-за child_rc=1/OOM |
| Mutants | `MUTANT_REJECTED` (v3 evidence retained) |
| Execution gate | v4, **13/13** regression controls PASS |
| Observer protocol | v4, **20/20** protocol controls PASS (admin/provider split) |
| Verdict forgery | single-surface REJECTED; combined `RESIDUAL_FORGERY_POSSIBLE` (untrusted only) |
| Build escape | REJECTED, `ENOENT`, host marker absent |
| Symlink escape | **8/8** controls PASS; исходная auditor-проба отклонена |
| Isolation controls | **21/21** PASS (build + runtime + cgroup) |
| Observer SQLite | вне candidate mount; candidate — provider socket only |
| Approved obligations | `APPROVED`; initial approval повторно не требуется |
| Historical resources | 2.9 GiB working set, 855 MiB Oracle peak — historical, не current |
| Current resources (v4) | 12G runtime cgroup, NODE heap 6144 MB, 34/34 harness, 7.2 GiB free disk, 3.9 GiB available RAM |
| Historical independent audit | `INCONCLUSIVE_FOR_HARD` на `542caefc` |
| Current independent audit | `AWAITING_INDEPENDENT_ACCEPTANCE` (remediation, не self-acceptance) |
| Trusted-revision calibration | `READY` при условии чистого v4 positive rerun |
| Untrusted model execution | `NOT_READY` (B3 same-process residual) |
| Production isolation | `NOT_IMPLEMENTED`: same host UID |
| Full Docker 20 GiB | `NOT_MET` |
| READY_FOR_AB / MAIN_AB_AUTHORIZED | false / false |

## Блокеры

1. **B1:** код fail-closed gate готов (13/13), но чистый v4 positive rerun на
   Medusa не выполнен; WebAssembly teardown OOM смягчён, не подтверждён.
2. **B2:** закрыт кодом и 8/8 controls.
3. **B3:** частично; combined control показывает residual. Нужен
   process/UID-separated module host; `UNTRUSTED_MODEL_EXECUTION_READY=false`.
4. Separate host UID/host identity не выполнена: нужен root/CAP_SETUID или
   setuid `newuidmap`/`newgidmap` + subuid/subgid, либо выделенный host user.
5. Full Docker/monorepo 20 GiB не подтверждён.
6. Ранее раскрытый evaluator research остаётся раскрытым; history rewrite не
   выполнялся без авторизации владельца.
7. Scored arm / main A/B / coding models не запускались.
8. #17865 не переоткрывается; Split Payments не реализовывался.

## Решения владельца

1. Сохранять `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.
2. Не переоткрывать hard qualification #17865, не реализовывать Split Payments.
3. Выполнить v4 clean positive rerun до следующей scored-калибровки.
4. Не запускать untrusted model candidates до process/UID-separated module host
   и успешного combined forgery control.
5. Для production isolation предоставить отдельный host UID/host и host-level
   egress allowlist.
