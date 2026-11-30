# Medusa #17865 — контрольный кандидат

**Классификация:** `CALIBRATION_CONTROL` + `ISSUE_DERIVED_ADAPTED_TASK`.
**Не hard, не pristine, не unseen.** Сложность для модели — `UNMEASURED`.

## Файлы

| Файл | Кому | Содержимое |
|---|---|---|
| `CANDIDATE_TASK_EN.md` | будущим arms | Нейтральная постановка: наблюдаемый дефект + шесть обязательств, без issue ID/URL, путей, lock/CAS-рецептов и hidden tests. |
| `PRIVATE_EVALUATION_PLAN_RU.md` | evaluator/owner | Root cause, baseline repro, Oracle, мутанты, preservation, tamper, что нельзя отправлять. |
| `README_RU.md` | owner | Этот файл: классификация и границы. |

## Почему контроль, а не hard

Независимый аудит 30.11.2026 признал #17865 `REJECT_DIFFICULTY` для hard-A/B: локальная отсутствующая критическая секция, готовый примитив, 50 примеров в дереве, публичный рецепт. Контрольная ценность сохраняется: это реальный concurrency-дефект с несколькими наблюдаемыми обязательствами и хорошим набором мутантов. Но результат нельзя выдавать за измерение hard-сложности.

## Статусы

| Аспект | Статус |
|---|---|
| Source pin | `9ae9e32…` / tree `ab48769a…`, Medusa 2.23.0, core MIT |
| Baseline repro | `NOT_RUN` |
| Oracle | `NOT_BUILT` |
| Preservation checks | `DESIGN_ONLY` |
| Negative controls | `DESIGN_ONLY` |
| Full SDVG | `NOT_VERIFIED` |
| READY_FOR_AB | `false` |
| MAIN_AB_AUTHORIZED | `false` |

## Границы

- Не реализовывать production fix и full hidden Oracle без отдельного approval.
- Не запускать модель на задаче в рамках этого этапа.
- Не смешивать этот пакет с hard-корпусом и не переносить результат в основной A/B.
- Не передавать `PRIVATE_EVALUATION_PLAN_RU.md` и `SOURCE_PINS.json` в arms.
- Шесть обязательств в candidate task — черновик; владелец должен утвердить их до scored run.
