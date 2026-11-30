# #17865 — приватный план контроля качества (CALIBRATION_CONTROL)

**Не отправлять кандидатным arms.** Этот файл содержит приватную исследовательскую информацию: root cause, предполагаемые реализации, мутанты и дизайн Oracle. Он отделён от `CANDIDATE_TASK_EN.md`.

## 1. Классификация

- `CALIBRATION_CONTROL` и `ISSUE_DERIVED_ADAPTED_TASK`.
- Не `hard`, не `pristine`, не `unseen`.
- Сложность для модели остаётся `UNMEASURED`; отказ `REJECT_DIFFICULTY` относится к hard-корпусу, а не к калибровочной ценности.
- `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.

## 2. Исходный дефект (приватно)

На pinned source:
- `replaceAccountHolder` читает текущего holder, создаёт нового у провайдера, обновляет локальную запись и **безусловно** удаляет старого provider holder.
- `createPaymentSessionsWorkflow` в ветке `account-holder-not-found` вызывает replacement и затем создаёт сессию; блокировки/сериализации по customer+provider нет.
- Два параллельных workflow одного customer: второй приходит со stale-ответом, заменяет Y на Z и удаляет Y, на который ссылается успешная сессия первого.

Файлы и OID — в `SOURCE_PINS.json`; не копировать пути в candidate task.

## 3. Соответствие кандидатным обязательствам

| Кандидатное обязательство | Наблюдаемое семейство | Мутант, который ломает только его |
|---|---|---|
| 1. Valid association | A конкурентная согласованность | lock только вокруг replacement; lock по collection/cart; lock без `executeOnSubWorkflow` |
| 2. Stale response | A (тот же interleaving) | отсутствие проверки актуальности / CAS без retry |
| 3. Retry/idempotency | A + B | повторный recovery создаёт churn; «починка» отключением recovery |
| 4. Failure/cancellation/compensation | C | acquire без release/компенсации; чужой owner |
| 5. DB/provider consistency | A–C | обновление БД без provider delete/или наоборот |
| 6. Guest compatibility | D | lock вне customer-ветки; требование customer для guest |

Семейства A–D наблюдаемо неэквивалентны, но одна корректная lock-пара закрывает все; это важно для интерпретации результата, а не для допуска в hard-корпус.

## 4. План детерминированного baseline repro

Цель — воспроизвести исходный дефект без production fix и без live credentials.

1. **Окружение.** Pinned source, ephemeral PostgreSQL (свой контейнер/instance), Redis при необходимости, fake payment provider на loopback. Не использовать shared Postgres 5432 без отдельного разрешения.
2. **Данные.** Один synthetic customer, provider `pp_fake`, два payment collection, один account holder X.
3. **Барьеры.** Fake provider:
   - первый вызов `createPaymentSession` для обеих коллекций возвращает `ACCOUNT_HOLDER_NOT_FOUND` для X;
   - второй workflow удерживается на барьере до завершения recovery первого;
   - после recovery первого второй получает stale-ответ и вызывает replacement с исходным внутренним ID.
4. **Ожидание baseline.** Оба workflow завершаются, но успешная сессия первого ссылается на provider customer Y, который удалён вторым; fake provider не знает Y. Это `BASELINE_DEFECT_REPRODUCED`.
5. **Контроль.** Тот же сценарий с private reference (lock или CAS) проходит; baseline без fix — падает. Если baseline не падает детерминированно, статус `BASELINE_REPRO_UNCONFIRMED`, не выдавать за успех.
6. **Артефакты.** Команды, seed, барьеры, provider log, DB dump/IDs, exit codes, время, RSS/disk.

Реализация reproducer — только после license/runtime approval; в текущем этапе не строится.

## 5. Oracle design (design only)

- **Baseline negative:** точный tree без fix; A падает.
- **Credible positive:** private lock-реализация (customer-scoped, acquire до чтения customer, удержание через создание сессии, `executeOnSubWorkflow`, release/компенсация).
- **Legal alternative:** optimistic CAS по `external_id` + повторное чтение/retry; Oracle проверяет состояния, а не наличие lock.
- **Мутанты:**
  1. lock только вокруг `replaceAccountHolder` → A падает;
  2. lock по `payment_collection_id`/`cart_id` → A падает;
  3. lock без `executeOnSubWorkflow` → A падает в дочернем workflow;
  4. acquire без release/компенсации или чужой owner → C падает;
  5. глобальный lock всех customer → preservation/поведение разных customer (только если владелец утвердит как контракт; иначе не использовать как обязательный мутант);
  6. отключение recovery → B падает;
  7. DB update без provider delete / provider delete без DB update → E (consistency) падает.
- **Preservation:** guest/customerless; genuine missing-holder recovery; существующие 66 payment-тестов.
- **Tamper resistance:** evaluator-owned Jest config, hidden test IDs/count, `--runTestsByPath`, `--runInBand`, read-only source copy, hash before/after, проверка `wasInterrupted`, `numPendingTests`, `numTodoTests`, `numFailedTestSuites`, уникальности fullName. Кандидат не должен иметь доступа к Oracle-файлам.
- **Reporting:** `FULL_TASK_SUCCESS=1` только при всех mandatory obligations; partial — отдельный статус.

## 6. Preservation / negative controls

- Guest: сессия без customer создаётся как на baseline; lock/recovery не вызываются.
- Genuine recovery: при реально отсутствующем holder замена и сессия проходят.
- Existing tests: 66 payment + 3 workflow retry должны остаться PASS; нельзя удалять/ослаблять тесты.
- Negative controls: fake success без изменения provider state; удаление только локальной записи; возврат старого holder; глобальная сериализация (если контракт утверждён); stale response без барьера (флаки).
- Resource negative: baseline не должен «проходить» из-за таймаута/пропуска теста; проверять Jest exit/JSON.

## 7. Что нельзя отправлять в arms

- Этот файл, `SOURCE_PINS.json` с путями, root cause, lock/CAS-рецепты, имена hidden tests, мутанты, baseline reproducer, private research.
- Issue URL/ID, публичную подсказку, будущую Git-историю, `.git`, патчи.
- Кандидатный task — только `CANDIDATE_TASK_EN.md`, без этого плана.

## 8. Ресурсы и блокеры

- Текущий хост: 1.05 GiB free, 2.07 GiB RAM available, Node 22.19.0, yarn/Redis отсутствуют; focused baseline не запускается.
- Для focused native нужно ≥8 GiB free + ≥4 GiB RAM; для full Docker — ≥20 GiB + ≥4 GiB. 5–6 GB не подтверждены.
- Baseline/Oracle — `NOT_RUN`/`NOT_BUILT`; нужен отдельный хост и разрешение.
- Лицензия: re-pin `9ae9e32` даёт MIT core; Enterprise остаётся только RBAC/OIDC/Audit. Не включать эти флаги.

## 9. Нужные approvals

1. Утвердить публичный candidate task и шесть обязательств.
2. Утвердить Oracle scope, hidden-test policy и baseline reproducer до реализации.
3. Отдельно решить, является ли «разные customer не сериализуются» обязательным контрактом; иначе не включать в mandatory Oracle.
