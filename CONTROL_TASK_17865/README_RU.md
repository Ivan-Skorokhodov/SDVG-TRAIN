# Medusa #17865 — контрольный кандидат

**Классификация:** `CALIBRATION_CONTROL` + `ISSUE_DERIVED_ADAPTED_TASK`.
**Не hard, не pristine, не unseen.** Сложность для модели — `UNMEASURED`.

## Файлы

| Файл | Кому | Содержимое |
|---|---|---|
| `CANDIDATE_TASK_EN.md` | будущим arms | Нейтральная постановка: наблюдаемый дефект + шесть обязательств, без issue ID/URL, путей, lock/CAS-рецептов и hidden tests. |
| `README_RU.md` | owner | Этот файл: классификация и границы. |

Приватный baseline reproducer, Oracle, мутанты, preservation/tamper-проверки и
root-cause исследование **не находятся в этом репозитории**. Они ведутся в
отдельном рабочем пространстве оценщика вне SDVG-TRAIN и не передаются
кандидатным arms.

Ранее опубликованный evaluator research считается **постоянно раскрытым**.
Public Git history не переписывалась без отдельной авторизации владельца.
Candidate export обязан быть `git archive` без `.git`, а network egress к
GitHub должен быть заблокирован; см. `docs/EVALUATOR_DISCLOSURE_RU.md`.

## Почему контроль, а не hard

Независимый аудит 30.11.2026 признал #17865 `REJECT_DIFFICULTY` для hard-A/B: локальная отсутствующая критическая секция, готовый примитив, 50 примеров в дереве, публичный рецепт. Контрольная ценность сохраняется: это реальный concurrency-дефект с несколькими наблюдаемыми обязательствами и хорошим набором мутантов. Но результат нельзя выдавать за измерение hard-сложности.

## Статусы

| Аспект | Статус |
|---|---|
| Source pin | `9ae9e32…` / tree `ab48769a…`, Medusa 2.23.0, core MIT |
| Baseline repro | `REAL` (payment 65/66; workflow 35/39; baseline-negative confirmed) |
| Oracle | `BUILT_AND_EXECUTED_INDEPENDENT_SANDBOX_V3` (observer protocol v3) |
| Preservation checks | `PASS_BASELINE_AND_POSITIVE` |
| Negative controls | `PASS: 15 observer protocol + 21 build/runtime isolation; historical report/provenance controls preserved` |
| Candidate build isolation | `PASS_SANDBOXED_NO_HOST_PRIVATE_PATHS` |
| Verdict manipulation control | `PASS: observer and verdict forgery rejected` |
| Jest report verifier | `DIAGNOSTIC_ONLY` |
| Full SDVG | `PARTIAL_VERIFIED` |
| Harness | `PASS 34/34` |
| READY_FOR_AB | `false` |
| MAIN_AB_AUTHORIZED | `false` |

## Границы

- Не реализовывать production fix в upstream Medusa.
- Не запускать модель на задаче в рамках этого этапа.
- Не смешивать этот пакет с hard-корпусом и не переносить результат в основной A/B.
- Не добавлять в публичный репозиторий приватные evaluator-материалы, root cause, мутанты, hidden tests и expected outputs.
- Шесть обязательств **уже утверждены**; повторное initial approval не требуется. Scored arm по-прежнему не авторизован.
