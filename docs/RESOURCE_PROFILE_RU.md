> **HISTORICAL resource profile.** Не использовать как current; current-измерения — в `FINAL_READINESS_MATRIX.json` и `evidence/resource-measurements-v3-20261201.json`.

# Ресурсный профиль и минимальный план исполнения

Дата: 01.12.2026. Статус: **Medusa baseline — `NOT_RUN` / `INFRA_BLOCKED`; harness-тесты — PASS**.

## 1. Измерено на текущем хосте

Команда: `./scripts/resource-profile --profile focused --target-gb 6`.

| Параметр | Значение |
|---|---|
| Free `/` | **1.34 GiB** (в других замерах 0.97–1.05 GiB; меняется от нагрузки) |
| RAM available | **2.26 GiB** (в других замерах 2.07–2.24 GiB); требование 4 GiB |
| Swap | 4.0 GiB, free 0 GiB |
| CPUs | 12; cgroup cpu.max = `max` |
| Inodes free | 5 292 831 |
| Node | `v22.19.0` (Medusa 2.23.0 engine `>=22.22.0`) |
| Yarn | отсутствует в PATH |
| Docker | client/server 29.1.3; compose 5.0.0 |
| PostgreSQL | listener 5432 есть, но это не наш ephemeral instance |
| Redis | listener 6379 отсутствует |
| Caches | npm 105 MiB, uv 189 MiB, yarn cache отсутствует |

Read-only preflight (независимый аудит 30.11.2026) дал те же порядки: 1.01–1.05 GiB free, 2.07–2.46 GiB RAM available, `resource_feasible_for_docker_baseline=false`.

## 2. Размер исходников и фикстур

| Компонент | Размер |
|---|---|
| Medusa `542caefc` tar.gz | 47 586 148 байт (45.4 MiB) |
| Tar stream | 352 742 470 байт (336.4 MiB) |
| Файлов | 25 303 |
| На диске после распаковки | 463 MiB |
| Git shallow checkout | source + `.git`, ориентировочно 500–550 MiB |
| Пять fixture refs | tree-only, без полного checkout (см. `scripts/prepare-sdvg-refs`) |

`9ae9e32` — license-only commit; размер дерева практически тот же.

## 3. 5–6 GB: расчёт и вывод

Владелец говорит «5–6 ГБ». Это decimal GB:

- 5 GB = **4.66 GiB**;
- 6 GB = **5.59 GiB**.

Текущий focused-порог в `resource-profile` — **8 GiB free + 4 GiB RAM**, потому что:
- после source (~0.5 GiB) и 20% safety margin от 5.59 GiB остаётся ~4.0 GiB на `node_modules`, build, Jest cache и тестовую БД;
- монорепозиторный `yarn install` (2108 резолюций, `node-modules`, `global cache off`) не измерен; исторический README упоминает native-прогон 66/3 с 842 MiB peak RSS, но owner packet с install/test logs отсутствует;
- full Docker дополнительно требует base images, слои и build cache; текущий gate 20 GiB нельзя снижать без измеренного focused-профиля.

**Вывод:** 5–6 GB **не подтверждены** и не должны считаться достаточными. `resource-profile` показывает `fits_with_20pct_margin=false`. Нужен выделенный хост и фактический замер `du`/`time -v` до снижения gate.

## 4. Проблема focused install

В Yarn 4 `yarn workspaces focus` требует plugin-workspace-tools; в репозитории его нет. Текущий `yarn install --immutable` в `scripts/run`/Dockerfile ставит зависимости **всего workspace**, а не только Payment. Поэтому:

- «focused native» пока является профилем-целью, не реализованным install-режимом;
- нельзя утверждать, что он влезает в 5–6 GB;
- для реального focused-режима нужно либо добавить plugin и `workspaces focus`, либо подготовить отдельный dependency manifest с тем же lockfile и проверить, что сборка Payment/framework не тянет лишнее;
- любое изменение состава зависимостей требует нового manifest и проверки, что source bytes для обеих arms одинаковы.

## 5. Что можно выполнить без полного install

- `scripts/source fetch` — shallow checkout pinned commit (≈0.5 GiB).
- `scripts/prepare-sdvg-refs` — перегенерация пяти refs из tree-объектов без checkout (KiB).
- `python3 -m unittest discover -s tests` — HISTORICAL: 27 harness-тестов на момент этого профиля. Текущий канонический harness — 34/34, см. `evidence/harness-tests-v3-20261201.log`.
- `scripts/resource-profile` — read-only измерение, без Docker prune.
- `isolation/verify_negative_controls.sh` — bwrap negative controls (PASS).

## 6. Попытка source fetch 01.12.2026

`./scripts/source fetch` завершился ошибкой DNS `Could not resolve host: github.com`; checkout не создан. Это `INFRA_BLOCKED`, не неверный pin: commit/tree проверены через локальный partial clone и GitHub raw. Лог — `evidence/source-fetch-attempt-20261201.log`.

## 7. Чего не хватает для baseline

1. ≥8 GiB free и ≥4 GiB available RAM (focused) или ≥20 GiB + ≥4 GiB (Docker).
2. Node 22.22.0+ или pinned Docker image.
3. Yarn 4.18.1 из дерева.
4. Свой ephemeral PostgreSQL и Redis; не shared 5432.
5. Разрешение на запуск (license/runtime), которого сейчас нет.

После этого:

```bash
./scripts/source fetch
./scripts/qualification-preflight
./scripts/resource-profile --profile focused --source source --target-gb 6
./scripts/check-upstream   # или ./scripts/run для Docker
```

Замерять: peak disk (`du -sb` до/пик/после), peak RSS (`/usr/bin/time -v`), wall time каждого suite, Jest JSON, exit codes. Только после этого можно обсуждать снижение 20 GiB gate или подтверждение 5–6 GB.

## 8. Sequential execution и кэши

- Payment и workflow suites используют один `node_modules`/build; последовательный запуск не удваивает install.
- Docker: один образ, эфемерные контейнеры; пик — build + image layers.
- Кэши: npm/uv есть, yarn — нет; для Medusa они не дают большой экономии.
- Offline после подготовки возможен, если зависимости и образы зафиксированы; network нужен только на этапе fetch/install.

## 9. Ограничения

- Все числа — снимок хоста; при изменении нагрузки free disk/RAM меняются.
- `peak_disk`/`peak_rss` = `null`: реального build/run не было.
- 66/3 — статический счётчик тестов, не исполненный suite.
- Исторический native 66/3 — `UNVERIFIED_HISTORICAL`.
- Docker-ресурсы других задач не удалялись и не pruning-ились.
