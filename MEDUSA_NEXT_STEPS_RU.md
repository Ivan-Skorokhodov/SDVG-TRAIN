# Medusa — исправления оснастки и следующий допуск

Основа патча: SDVG-TRAIN `5ec71e34dc586e02ce2240ecb957cfc28d3c5b63`, tree `8dfb7c6ebd268e71706f48a9cc8d84838e12dca0`. Целевой SDVG `81f32bc881fb202eccca82f9182756c19006e79c`, tree `a9851c9ad7b254d4e6deb0fa204f8f7bae172726`.

## Что изменено

- `check-qualification` + `qualification_packet.py`: полное покрытие manifest, точные статусы и типы, отсутствие дубликатов, symlink/path traversal, отказ от A/B authorization внутри qualification. Проверка не подтверждает полномочия, смысл evidence и независимость аудитора. Запускать на доверенной неизменяемой копии пакета. Не обрабатывать одновременно изменяемую папку. Формат GNU SHA256SUMS с обычными относительными путями; экранированные имена отклоняются. Исторический пакет не предоставлен для повторной проверки.
- `source`: чистый staging checkout без игнорируемых/незарегистрированных файлов, отказ от symlink корня. Не передавать staging `.git` кандидату; отдельно проверить экспорт и лицензию. Это не sandbox.
- `check-upstream`: дополнительный отказ от pending/todo/failed suites и прерванного запуска. `check-jest-identities` дополнительно проверяет точный набор fullName, а не только количество. Для каждого suite независимый reviewer должен зафиксировать `{"suite_path":"путь/к/spec.ts","full_names":[...]}` из проверенного базового прогона и сопоставить с исходниками. Не генерировать expected из проверяемого отчёта. Никакого candidate Oracle из JSON.
- `run-pinned-review`: сборка wheel из точного Git archive, locked runtime deps, свежая venv, offline-only uv 0.12.21, проверка версии и происхождения import, журнал и SHA-256. Вспомогательный replay пяти исторических unsigned review controls на новом SDVG; не меняет исторический `cases.json`. Требует доступного локального кэша зависимостей/build backend и Python 3.12. При отсутствии — BLOCKED, без fallback. Это не доказательство корректности валютной логики или full treatment.
- `qualification-preflight`: только наблюдение хоста, без установки/сборки/модели. `tests/test_lab_hardening.py`: синтетические позитивные и отрицательные тесты проверок пакета и идентичности Jest.

## Порядок запуска

```bash
python3 -m unittest discover -s tests -p 'test_*.py' -v
./scripts/qualification-preflight
./scripts/check-qualification /path/to/owner-packet
# После подтверждения scope и доступа к точному SDVG checkout:
./scripts/run-pinned-review /path/to/sdvg
```

Проверка точного списка тестов после независимо зафиксированного baseline:

```bash
./scripts/check-jest-identities /path/to/payment.json /path/to/payment-frozen-names.json --jest-exit 0
```

`--jest-exit` брать из фактического журнала, не предполагать 0. После подтверждения прав на runtime, ресурсов и остатка бюджета отдельно выполнить доверенный Docker baseline `./scripts/run`; сохранить результаты 66/3 и реальные имена, проверку сети и очистки. Отдельно выполнить валютные controls по `sdvg/README.md` (in-tree vs baseline test). Не считать их A/B.

## Обязательные открытые gates (не закрыты патчем)

1. Owner: применимый лицензионный scope полного дерева или отдельный pinned разрешённый срез; остаток первоначального 120-min qualification cap, при необходимости новый бюджет. Разрешение только на узкий baseline runtime.
2. Q-Agent: на исходном pinned Medusa воспроизвести #17865 через deterministic local fake provider + контролируемый порядок событий; никаких model/fix/hidden full Oracle. Сохранить exact source, команды, исходные результаты и затраты. Отдельно оценить, делает ли публичная подсказка задачу механической; Q/H и независимый challenge. При тривиальности — REJECT_DIFFICULTY, без доработки задачи после просмотра результатов модели.
3. DEV-2: TypeScript structural capability/unknown frontier и scoped impact на отдельном нейтральном fixture. Не объявлять весь TypeScript unsupported, если имеется bounded text analysis. Не передавать решение #17865 анализатору.
4. DEV-3: current-main installed-wheel CI, authority regressions, нейтральный secure actual OpenCode/model/gateway/controller/Oracle/receipt/review/acceptance E2E. Отдельно реальные isolation/egress probes. Не использовать Medusa для smoke.
5. Только после независимой qualification и owner decision: публичный продуктовый spec, независимый behavioral Oracle и evaluator (отдельно от worker), negative and positive controls, frozen prereg, одинаковые model/source/facts/budgets, all attempts ledger. Main A/B требует отдельного owner GO.

Состояние квалификации остаётся `INCONCLUSIVE`, `BASELINE_REPRO=NOT_RUN`, `INDEPENDENT_ORACLE=NOT_BUILT`, `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`. Патч не закрывает license, runtime, semantic quality, production trust, provider или CI. Не изменять frozen historical owner packet для прохождения новой проверки.
