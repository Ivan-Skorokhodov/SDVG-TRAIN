# Readiness matrix — Medusa #17865 control

**Вердикт:** `REJECT_DIFFICULTY` для hard-корпуса; контрольный кандидат подготовлен как `CALIBRATION_CONTROL` / `ISSUE_DERIVED_ADAPTED_TASK`.
**Hard candidate:** нет. **Calibration control:** да. **READY_FOR_AB:** false. **MAIN_AB_AUTHORIZED:** false.

## Q01–Q10

| Gate | Статус | Причина |
|---|---|---|
| Q01 REAL_ISSUE | PASS | Issue открыт, body hash проверен, исходник подтверждает дефект. |
| Q02 SNAPSHOT_PINNED | PASS | `9ae9e32` / `ab48769a`; core MIT; build instructions есть; runtime не запускался. |
| Q03 NO_READY_SOLUTION | FAIL | Патча нет, но публичный issue даёт near-copyable рецепт и регрессию. |
| Q04 MULTI_OBLIGATION | PASS | Четыре семейства A–D различимы; collapse к одной lock-паре учтён. |
| Q05 ORACLE_FEASIBLE | PASS_MODEL_VALIDATED | Компоненты Oracle реализованы; детерминированная модель 6/6 PASS. Реальный Medusa adapter — NOT_RUN. |
| Q06 ENV_FEASIBLE | PASS_FOCUSED_NATIVE_ALT_PATH | Payment 65/66, workflow-engine 35/39 исполнены под `/tmp` с ephemeral PG/Redis. `/home` по-прежнему мал; Docker baseline не запускался. |
| Q07 FAIR_INPUT | PENDING | Нейтральная задача подготовлена, но не утверждена; arms не запускались. |
| Q08 RISK_AND_LICENSE | PASS | Core MIT на `9ae9e32`; Enterprise только RBAC/OIDC/Audit и не включается. |
| Q09 MODEL_NOVELTY | UNKNOWN | Upstream fix нет; training exposure недоказуема. |
| Q10 INDEPENDENT_CHECK | PASS | Независимый аудит выполнен; процедурно. |

## H01–H08

| Gate | Статус | Причина |
|---|---|---|
| H01 NEW_BEHAVIOR_MISSING | PASS | Нет lock, delete безусловный. |
| H02 INDEPENDENT_OBLIGATIONS | PASS | Четыре наблюдаемых семейства; один primitive закрывает все. |
| H03 NO_TRIVIAL_REVERT_OR_COPY | FAIL | Публичный рецепт; offline не убирает training exposure. |
| H04 NONTRIVIAL_REASONING | FAIL | Решения = параметры primitive; частичные ремонты перечислены. |
| H05 DISCRIMINATIVE_ORACLE_POSSIBLE | PASS_MODEL_VALIDATED | Модель различает baseline, lock/CAS, db-only, provider-only, no-recovery. Реальный adapter — NOT_RUN. |
| H06 FAIR_NONLEAKING_TASK | PENDING | Candidate task есть; approval/isolation run нет. |
| H07 COST_AND_RUNNABILITY | PARTIAL_PASS_FOCUSED | Измеренный fresh working set ≈2.8 GiB (tree+cache+2 images); focused native прошёл. Full Docker 20 GiB не подтверждён. |
| H08 INDEPENDENT_CHALLENGE | FAIL | Задача medium/механическая, не hard. |

## Infrastructure

| Аспект | Статус |
|---|---|
| Source re-pin | PASS |
| License scope (core MIT) | PASS |
| Fixture refs regenerated | PASS |
| Fixture patches identical | PASS |
| Historical evidence preserved | PASS |
| Harness tests | PASS 27/27 |
| Baseline repro | NOT_RUN / INFRA_BLOCKED |
| Oracle | NOT_BUILT |
| Isolation negative controls (bwrap) | PASS (local) |
| Production isolation | NOT_IMPLEMENTED |
| Full SDVG | NOT_VERIFIED |
| Ready for A/B | false |
| Main A/B authorized | false |

## Блокеры

1. Нет выделенного хоста: focused — ≥8 GiB free + ≥4 GiB RAM; Docker — ≥20 GiB + ≥4 GiB.
2. Node 22.22.0+ и yarn 4.18.1 отсутствуют на хосте.
3. Нет своего ephemeral PostgreSQL/Redis; shared 5432 не использовать.
4. Baseline 66/3 не прогнан на `9ae9e32`.
5. Oracle и concurrency repro не построены.
6. Production egress/gateway isolation не реализованы.
7. Full SDVG checkout/wheel/quota не подтверждены.

## Решения владельца

1. Утвердить/поправить шесть публичных обязательств.
2. Утвердить Oracle scope и hidden-test policy.
3. Выделить хост.
4. Решить, является ли «разные customer не сериализуются» обязательным контрактом.
5. Сохранять `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.

Полные evidence paths — в `READINESS_MATRIX.json` и `SOURCE_PINS.json`.
