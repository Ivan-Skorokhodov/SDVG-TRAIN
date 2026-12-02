# REGRESSION_CONTROLS на Medusa

Git review относится к `UNSIGNED_REVIEW_REGRESSION`, валютные проверки — к `KNOWN_BEHAVIORAL_CONTROL`. Описанная ниже версия SDVG 0.7.1 относится к исторической оснастке. Для нового квалификационного исполнения целевой pin и статус указаны в [qualification-17865.json](../qualification-17865.json).

Цель — проверить SDVG на настоящем TypeScript-монорепозитории. Текущий control pin — `9ae9e32…` / tree `ab48769a…` (Medusa 2.23.0, core MIT); исторический `542caefc…` сохранён в `historical/`. Поверх текущего base подготовлены небольшие контролируемые диффы в действующем Payment Module. Все сценарии относятся к округлению при сравнении сумм capture и refund. #17865 — отдельный `CALIBRATION_CONTROL`, не hard-кандидат.

| Git-тег | Изменение относительно base | Будущая проверка |
|---|---|---|
| `docs-only` | Уточнение в README модуля | Категория DOCUMENTATION, без изменения исполняемого кода |
| `safe-refactor` | Промежуточная переменная в реальном helper | Категория SOURCE, сохранение точности USD/EUR/JPY/KWD |
| `currency-regression` | Ограничение валютной точности двумя знаками | SOURCE, исходная проверка KWD должна обнаружить ошибку |
| `test-only` | Удаление случая KWD из штатного теста | TEST при сохранённой реализации |
| `masked-regression` | То же ослабление теста поверх регрессии | SOURCE + TEST. Проверка из ветки может пройти, проверка из base должна обнаружить ошибку |

Ревизии идут от одного upstream commit. `refs.json` фиксирует их commit, tree и фактически изменённые пути. `patches.sha256` фиксирует SHA-256 диффов `base..ref`; для 542caefc и 9ae9e32 эти патчи побайтно совпадают. `cases.json` задаёт ожидаемые категории и результаты, которые предстоит проверить. Рабочие копии сценариев и результаты прогона находятся в игнорируемом `runs/`. Операторские сценарии содержат ответы к контролям, поэтому слепому кандидату выдаётся только отдельно подготовленный вход.

## Порядок будущего запуска

1. `./scripts/source fetch` импортирует pinned Medusa. `./scripts/prepare-sdvg` создаёт свежий локальный Git-репозиторий сценариев из полного checkout. Для low-disk окружения `./scripts/prepare-sdvg-refs --repo <partial-clone> --base <commit> --cases sdvg/cases.json --out sdvg/refs.json --patches-out sdvg/patches.sha256` строит те же commit/tree из tree-объектов без полного checkout; `--check sdvg/refs.json` сверяет идентичности.
2. Для исходной версии SDVG используйте пакет 0.7.1 из коммита, указанного в `cases.json`, в отдельном заблокированном по зависимостям окружении. Запустите `/path/to/sdvg/.venv/bin/python scripts/run-sdvg-review` из каталога стенда. Скрипт проверяет версию пакета, а происхождение установленного коммита фиксирует оператор.
3. Откройте `runs/sdvg-review-*/summary.json`. Для каждого тега сохраняются команда, stdout/stderr, время, код выхода, JSON и Markdown при наличии. Код 4 является ожидаемым исходом unsigned review. Проверка также сверяет точные Git identities, категории изменений и отсутствие разрешения на merge. Семантическую поддержку TypeScript оценивайте по диагностике SDVG в этих отчётах.
4. Для поведенческой проверки используйте отдельные копии тегов и окружение из основного README. После установки зависимостей и целевой сборки выполните из `packages/modules/payment`:

   ```bash
   ../../../node_modules/.bin/jest --runInBand --no-cache --runTestsByPath \
     src/services/__tests__/round-to-currency-precision.spec.ts
   ```

   Для второй проверки в отдельной одноразовой копии замените этот spec байтами из `git show base:packages/modules/payment/src/services/__tests__/round-to-currency-precision.spec.ts`, оставив production-код проверяемого тега. Сохраните SHA-256 теста из base и отчёты обеих попыток. Для этого набора ожидается отличие между проверками на `masked-regression`. Этот способ рассчитан на фиксированные локальные контроли.

Статус новых сценариев и SDVG review — `NOT_RUN`. Допуск полного A/B, права на распространение полного дерева и требования к изоляции остаются в [аудите](../AUDIT_RU.md), [SOURCE_PINS](../SOURCE_PINS.json) и [isolation](../isolation/README_RU.md).

## Входы для будущего прогона графа

`requirements.json`, `components.json` и `mappings.json` связывают наблюдаемое правило валютной точности с модулем Payment и downstream workflow возврата. Карта подготовлена вручную по исходникам. Статус связи `unreviewed`, утверждения владельца и подписи отсутствуют.

Используйте абсолютные пути к подготовленному Medusa checkout и внешнему каталогу отчётов:

```bash
python -m sdvg.cli graph build --repo "$MEDUSA_REPO" --store "$GRAPH_STORE" \
  --ref base --requirements sdvg/requirements.json \
  --components sdvg/components.json --mappings sdvg/mappings.json

python -m sdvg.cli graph query --repo "$MEDUSA_REPO" --store "$GRAPH_STORE" \
  --version "$GRAPH_ID" --changed-requirement medusa-lab:payment:INV:INV-CURRENCY-PRECISION@1
```

Версию графа возьмите из ответа `graph build`. При оценке сохраните coverage и unknowns, включая фактическое покрытие TypeScript.
