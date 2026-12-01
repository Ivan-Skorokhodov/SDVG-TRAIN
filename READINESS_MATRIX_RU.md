# Readiness matrix — Medusa #17865 control

**Вердикт:** `REJECT_DIFFICULTY` для hard-корпуса; контрольный кандидат подготовлен как `CALIBRATION_CONTROL` / `ISSUE_DERIVED_ADAPTED_TASK`.
**Hard candidate:** нет. **Calibration control:** да. **READY_FOR_AB:** false. **MAIN_AB_AUTHORIZED:** false.

## Q01–Q10

| Gate | Статус | Причина |
|---|---|---|
| Q01 REAL_ISSUE | PASS | Issue открыт, body hash проверен, исходник подтверждает дефект. |
| Q02 SNAPSHOT_PINNED | PASS | `9ae9e32` / `ab48769a`; core MIT; focused runtime и Oracle исполнены. |
| Q03 NO_READY_SOLUTION | FAIL | Патча нет, но публичный issue даёт near-copyable рецепт и регрессию. |
| Q04 MULTI_OBLIGATION | PASS | Четыре семейства A–D различимы; collapse к одной lock-паре учтён. |
| Q05 ORACLE_FEASIBLE | PASS_INDEPENDENT | Baseline/positive/два мутанта исполнены; build и runtime в bwrap; verdict — trusted observer outside candidate. |
| Q06 ENV_FEASIBLE | PASS | Node 22.22.0, yarn 4.18.1, ephemeral PG/Redis, focused native + real Oracle. `/home` мал; работа на `/tmp`. |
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
| H05 DISCRIMINATIVE_ORACLE_POSSIBLE | PASS_INDEPENDENT | Observer SQLite и verdict вне candidate mount; child Jest и app DB не являются verdict source. |
| H06 FAIR_NONLEAKING_TASK | PENDING | Candidate task есть; approval/isolation run нет. |
| H07 COST_AND_RUNNABILITY | PARTIAL_PASS | Working set ≈2.9 GiB; Oracle peak RSS 855 MiB, suites 330–366 MiB. Full Docker 20 GiB не подтверждён. |
| H08 INDEPENDENT_CHALLENGE | FAIL | Задача medium/механическая, не hard. |

## Infrastructure

| Аспект | Статус |
|---|---|
| Source re-pin | PASS |
| License scope (core MIT) | PASS |
| Fixture refs regenerated | PASS |
| Fixture patches identical | PASS (Git diff config pinned: `core.abbrev=8`) |
| Historical evidence preserved | PASS |
| Harness tests | PASS 32/32 |
| Baseline repro | REAL: 65/66, 35/39, 5 currency refs; baseline-negative confirmed |
| Oracle | BUILT_AND_EXECUTED_INDEPENDENT_SANDBOX_V2 |
| Candidate build isolation | PASS: bwrap, no host private paths |
| Observer outside candidate | PASS: SQLite unmounted, socket only |
| Verdict manipulation control | PASS: fake app-DB rows ignored; build escape rejected |
| Sandbox negative controls | PASS: 14 runtime + 7 build checks |
| Standalone Jest report verifier | DIAGNOSTIC_ONLY (not a verdict/trust boundary) |
| Historical evaluator disclosure | PERMANENTLY_DISCLOSED; history rewrite not performed without authorization |
| Production isolation | NOT_IMPLEMENTED: same-UID host limitation |
| Full SDVG | NOT_VERIFIED |
| Ready for A/B | false |
| Main A/B authorized | false |

## Блокеры

1. Full Docker/monorepo профиль ≥20 GiB не подтверждён; focused native и Oracle выполнены.
2. Production isolation с отдельным host UID/host и gateway allowlist — `DESIGN ONLY`; текущий bwrap-прототип same-UID.
3. Historical evaluator plan остаётся публично раскрытым; history rewrite требует отдельной авторизации владельца.
4. Full SDVG checkout/wheel/quota не подтверждены.
5. Owner approval публичной задачи, Oracle scope и Split contract — вне этого PR.

## Решения владельца

1. Утвердить/поправить шесть публичных обязательств.
2. Утвердить Oracle scope и hidden-test policy.
3. Решить, является ли «разные customer не сериализуются» обязательным контрактом.
4. Сохранять `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.
5. Для production isolation — отдельный host UID/host и gateway allowlist.

Полные evidence paths — в `READINESS_MATRIX.json` и `SOURCE_PINS.json`.
