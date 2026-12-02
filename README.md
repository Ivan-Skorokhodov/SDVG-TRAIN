# Medusa integration lab

Локальный стенд Medusa для контрольного кандидата #17865 и двух штатных интеграционных проверок. PostgreSQL хранит данные модульного теста Payment, Redis обслуживает тест движка workflow. Проверки выполняются на синтетических данных в одноразовом окружении. #17865 классифицирован как `CALIBRATION_CONTROL` / `ISSUE_DERIVED_ADAPTED_TASK`, не как hard/pristine.

## QUALIFICATION_17865

Текущая стадия, контрольный статус и целевой pin SDVG зафиксированы в [qualification-17865.json](qualification-17865.json) и [control-17865.json](control-17865.json). Независимый аудит 30.11.2026 отклонил #17865 как hard-кандидат (`REJECT_DIFFICULTY`), но сохранил контрольную ценность. Реальный focused native baseline и Oracle исполнены на Node 22.22.0: Payment 65/66 (единственное падение — противоречие pinned теста и pinned `joiner-config`, не окружение), workflow-engine 35/39 при 4 намеренных upstream `describe.skip`. Реальный #17865 baseline-negative подтверждён в независимом UID/net/mount sandbox: падает ровно concurrent-assertion, preservation/guest проходят; CAS positive control проходит 5/5; no-recovery и DB-only мутанты отклонены. В Oracle v3 candidate не может передать семантическое наблюдение (`record` удалён), а verdict строится из независимого provider-event log и отдельного чтения application DB; observer/verdict forgery и build escape отклонены. Harness — 34/34. Пять точных currency refs исполнены. Приватный evaluator и positive-control patch остаются вне публичного репозитория. См. [FINAL_SECURITY_DELTA_RU.md](FINAL_SECURITY_DELTA_RU.md), [OBSERVER_PROTOCOL_SECURITY.json](OBSERVER_PROTOCOL_SECURITY.json), [ISOLATION_NEGATIVE_CONTROLS.json](ISOLATION_NEGATIVE_CONTROLS.json), [FINAL_READINESS_MATRIX.json](FINAL_READINESS_MATRIX.json).

## FOLLOW_UP_PR

Follow-up PR: https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3 (stacked on PR #2; после merge перенацелить на `main`). Итоговый отчёт: [FINAL_INFRA_REPORT_RU.md](FINAL_INFRA_REPORT_RU.md).

## SOURCE_REPIN_20261201

Текущий control pin: commit `9ae9e32ca558d3a7985f2ec8f655ac182276a450`, tree `ab48769a7bf6ada3e29d21a51abf6b535d61e10e`, Medusa `2.23.0`. Это ближайший upstream-коммит, где core-пакеты перелицензированы в MIT; Enterprise остаётся только у `packages/modules/rbac/`, `packages/modules/providers/auth-oidc/`, `packages/modules/audit/`.

Историческая identity `542caefc…` / `070638fa…` / `2.22.7` сохранена в [historical/](historical/README_RU.md) и не перезаписывается. Подробный отчёт: [docs/SOURCE_REPIN_9AE9E32_RU.md](docs/SOURCE_REPIN_9AE9E32_RU.md). Проверка идентичностей и патчей: [SOURCE_PINS.json](SOURCE_PINS.json).

Полученный отдельно пакет можно проверить локально, без сети и запуска Medusa. Нужны Python 3, GNU coreutils и существующий pinned checkout в `source/`.

```bash
./scripts/check-qualification /path/to/owner-packet
```

Команда сверяет SHA-256, машинные статусы и Git-объекты. Для принятия кандидата аудитор отдельно проверяет Q/H и публикует собственный вердикт. До целевого прогона нужны решение о допустимом runtime scope и подтверждённый бюджет. Если публичная подсказка закрывает требования механической правкой, результат квалификации — отклонение кандидата по сложности.

## REGRESSION_CONTROLS

Следующие команды относятся к историческим контрольным сценариям и инфраструктуре стенда. Перед сборкой или исполнением сохранённого полного дерева подтвердите применимый лицензионный scope.

## Клонирование

```bash
git clone git@github.com:Ivan-Skorokhodov/SDVG-TRAIN.git
cd SDVG-TRAIN
./scripts/source fetch
```

GitHub хранит оснастку и зафиксированные идентификаторы сценариев. Импорт загружает Medusa напрямую из upstream. Для будущего SDVG review и графа используйте [инструкцию по сценариям](sdvg/README.md).

## Запуск

Требуется Linux, Git, Bash, GNU coreutils, Python 3.12, Docker Engine с BuildKit и Compose v2 с поддержкой `up --wait`. Для full Docker — 2 CPU, 8 ГиБ RAM и 20 ГиБ свободного диска. Для focused native — не менее 8 ГиБ свободного диска и 4 ГиБ доступной RAM; 5–6 GB (decimal) пока не подтверждены измерением. Скачивание исходников, образов и npm-зависимостей требует сети; после подготовки возможен offline. Репозиторий оператора хранит только конфигурацию и сценарии запуска. Импорт исходников создаёт локальный shallow checkout в `source/`.

Перед любыми тяжёлыми действиями выполните read-only проверку хоста:

```bash
./scripts/qualification-preflight
```

Она пишет `runs/qualification-preflight-*/preflight.json`, `preflight.log` и `SHA256SUMS`: CPU, RAM, cgroup, диск и inodes, версии инструментов, Docker, размеры кэшей, доступность Postgres/Redis, сеть, pin источника, фактическое время выполнения и нулевую стоимость. `resource_feasible_for_docker_baseline=false` означает, что Docker baseline не запускать; лицензия, остаток бюджета, права на runtime и host/network так не подтверждаются.

Дополнительный read-only профиль: `./scripts/resource-profile --profile focused --target-gb 6`. Он не удаляет Docker-ресурсы и пишет `runs/resource-profile-*/profile.json`. Текущий хост не проходит даже focused-порог; см. [docs/RESOURCE_PROFILE_RU.md](docs/RESOURCE_PROFILE_RU.md).

```bash
./scripts/source fetch
./scripts/run
```

`source.env` фиксирует upstream commit и tree. `images.env` фиксирует образы Node 22.22.0, PostgreSQL 17 и Redis 7.4 по digest. Сборка образа использует только файлы из зафиксированного Git tree и Yarn 4.18.1 из этого tree, с `--immutable` и проверкой checksum. Хостовые переменные и настройки платёжных аккаунтов в контейнер не передаются. У сервисов нет опубликованных портов. Сеть Compose в фазе проверки имеет `internal: true`. Контейнер тестов выполняется от пользователя `node`, с отключёнными capabilities и двумя CPU. Скачивание зависимостей происходит до фазы проверки.

Каждая попытка получает собственный Compose project и каталог `runs/upstream-*`. Там сохраняются журнал, версии, SHA-256 входов, идентификатор собранного образа, фактически присутствующие digest сервисных образов, проверка сети и очистки (`network-probe.json`, `probe-hostconfig.json`, `service-image-digests.txt`, `cleanup-verify.log`), сырые отчёты Jest и коды выхода. Перед Jest одноразовый контейнер проверяет доступность Postgres и Redis и блокировку внешнего TCP; неожиданный внешний доступ или остатки ресурсов после `down -v` дают ненулевой код. Ожидаются по одному конкретному suite и 66/3 успешно выполненных теста без пропусков, с уникальными полными именами. Имена сохраняются для сверки, отдельный эталонный список имён предстоит получить из проверенного прогона. Jest должен завершиться самостоятельно в пределах двух минут на suite. Скрипт удаляет ресурсы проекта и временный образ при штатном выходе и перехватываемых сигналах. При принудительном завершении процесса проверьте остатки через `docker compose ls`. Соседний файл `.sha256` проверяется из каталога попытки командой `sha256sum -c ../<имя-каталога>.sha256`.

## Границы стенда

Стенд предназначен для запуска доверенного pinned upstream. До исполнения кода кандидатов нужны отдельные раннеры, проверенная изоляция с ограничением исходящих соединений, независимый оценщик и разрешение владельца. В worker workspace передаётся только отдельно проверенный и разрешённый исходный слепок с утверждённой постановкой. Рабочая область оператора и пакет квалификации содержат служебные данные.

На control pin `9ae9e32` core-пакеты, включая `@medusajs/framework` и `@medusajs/core-flows`, лицензированы MIT. Enterprise Materials остаются только `packages/modules/rbac/`, `packages/modules/providers/auth-oidc/` и `packages/modules/audit/`; их feature flags не включаются. Штатный HTTP harness вызывает тестовую лицензию RBAC/OIDC/Audit, поэтому здесь выбраны модульные suites. Исторический `542caefc` содержал 53 Enterprise-пути, включая `packages/core/framework/src/policies/`; не использовать его без отдельного разрешения. Подробности — [docs/SOURCE_REPIN_9AE9E32_RU.md](docs/SOURCE_REPIN_9AE9E32_RU.md).

Подготовленные Git-сценарии для будущей проверки SDVG описаны в [руководстве по Medusa Payment](sdvg/README.md). Для low-disk окружения используйте `scripts/prepare-sdvg-refs` (tree/index/commit-tree без полного checkout).

Изоляция будущих arms и фактические negative controls: [isolation/README_RU.md](isolation/README_RU.md). Контрольная постановка #17865: [CONTROL_TASK_17865/README_RU.md](CONTROL_TASK_17865/README_RU.md).

Текущий статус и недостающие доказательства описаны в [аудите](AUDIT_RU.md) и [READINESS_MATRIX_RU.md](READINESS_MATRIX_RU.md). `AUDIT_RU.md` — исторический документ; актуальные решения — в `docs/` и `CONTROL_TASK_17865/`.

Ранее опубликованный evaluator research #17865 считается постоянно раскрытым; history rewrite без авторизации владельца не выполнялся. См. [docs/EVALUATOR_DISCLOSURE_RU.md](docs/EVALUATOR_DISCLOSURE_RU.md).
