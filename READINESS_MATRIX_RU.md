# Readiness matrix — Medusa #17865 control (v3)

**Вердикт:** `REJECTED_AS_HARD` для hard-корпуса; контрольный кандидат —
`CALIBRATION_CONTROL` / `ISSUE_DERIVED_ADAPTED_TASK`.
**Hard candidate:** нет. **Calibration control:** да.
**READY_FOR_AB:** false. **MAIN_AB_AUTHORIZED:** false. **production_trust:** false.
**Финальная ревизия:** git tag `pr3-final-v3-20261201`; предыдущий известный head
`262fea83c6da3d068b7a2723b54ea916e160fa70`.

Полная машиночитаемая версия — `FINAL_READINESS_MATRIX.json`.

## Q01–Q10

| Gate | Статус | Причина |
|---|---|---|
| Q01 REAL_ISSUE | PASS | Issue открыт, source подтверждает дефект. |
| Q02 SNAPSHOT_PINNED | PASS | `9ae9e32` / `ab48769a`; core MIT; v3 runtime исполнен. |
| Q03 NO_READY_SOLUTION | FAIL | Публичный issue содержит near-copyable рецепт. |
| Q04 MULTI_OBLIGATION | PASS | Четыре наблюдаемых семейства; обязательства утверждены и подтверждены. |
| Q05 ORACLE_FEASIBLE | PASS_INDEPENDENT_V3 | baseline-negative, positive 5/5, два мутанта, observer/verdict forgery rejected. |
| Q06 ENV_FEASIBLE | PASS | Focused native и реальный Oracle исполнены; cgroup/namespace boundary. |
| Q07 FAIR_INPUT | APPROVED_OBLIGATIONS_PENDING_SCORED_ARM | Обязательства уже утверждены; scored arm не авторизован. |
| Q08 RISK_AND_LICENSE | PASS | Core MIT на `9ae9e32`; Enterprise modules не включены. |
| Q09 MODEL_NOVELTY | UNKNOWN | Upstream fix нет; training exposure недоказуема. |
| Q10 INDEPENDENT_CHECK | HISTORICAL_PASS_CURRENT_PENDING | Аудит 30.11 — historical `542caefc`; v3 ждёт независимого acceptance. |

## H01–H08

| Gate | Статус | Причина |
|---|---|---|
| H01 NEW_BEHAVIOR_MISSING | PASS | Нет lock, delete безусловный. |
| H02 INDEPENDENT_OBLIGATIONS | PASS | Четыре семейства; обязательства утверждены. |
| H03 NO_TRIVIAL_REVERT_OR_COPY | FAIL | Публичный рецепт. |
| H04 NONTRIVIAL_REASONING | FAIL | Решения = параметры существующего primitive. |
| H05 DISCRIMINATIVE_ORACLE_POSSIBLE | PASS_INDEPENDENT_V3 | Protocol v3: нет `record`; verdict = events + evaluator-side DB. |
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
| Baseline repro | `BASELINE_NEGATIVE_CONFIRMED` |
| Positive control | `CANDIDATE_PASS` 5/5 |
| Mutants | `MUTANT_REJECTED` (no-recovery, db-only) |
| Observer protocol | v3, 15/15 protocol controls PASS |
| Verdict forgery | REJECTED, `CANDIDATE_FAIL` |
| Build escape | REJECTED, `ENOENT`, host marker absent |
| Isolation controls | 21/21 PASS (build + runtime + cgroup) |
| Observer SQLite | вне candidate mount; candidate — socket only |
| Approved obligations | `APPROVED`; initial approval повторно не требуется |
| Historical resources | 2.9 GiB working set, 855 MiB Oracle peak — historical, не current |
| Current resources | 8G cgroup, 15.7–22.7 s Oracle child, 34/34 harness, 7.2 GiB free disk, 3.9 GiB available RAM |
| Historical independent audit | `INCONCLUSIVE_FOR_HARD` на `542caefc` |
| Current independent audit | `AWAITING_INDEPENDENT_ACCEPTANCE` (self-verified) |
| Production isolation | `NOT_IMPLEMENTED`: same host UID |
| Full Docker 20 GiB | `NOT_MET` |
| READY_FOR_AB / MAIN_AB_AUTHORIZED | false / false |

## Блокеры

1. Separate host UID/host identity не выполнена: нужен root/CAP_SETUID или
   setuid `newuidmap`/`newgidmap` + subuid/subgid, либо выделенный host user.
   cgroup v2 и namespaces — реальная граница, но **не** separate host identity.
2. Full Docker/monorepo 20 GiB не подтверждён.
3. Текущий независимый аудит v3 не выполнялся; historical audit — другая ревизия.
4. Ранее раскрытый evaluator research остаётся раскрытым; history rewrite не
   выполнялся без авторизации владельца.
5. Scored arm / main A/B / coding models не запускались.
6. #17865 не переоткрывается; Split Payments не реализовывался.

## Решения владельца

1. Сохранять `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.
2. Не переоткрывать hard qualification #17865, не реализовывать Split Payments.
3. Для production isolation предоставить отдельный host UID/host и host-level
   egress allowlist.
4. Для текущего статуса Q10 заказать новый независимый acceptance audit v3.
