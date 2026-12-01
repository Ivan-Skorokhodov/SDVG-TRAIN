# Итоговый отчёт: MIT re-pin, ресурсы, контроль #17865 и изоляция

**Дата:** 01.12.2026.
**Репозиторий:** `https://github.com/Ivan-Skorokhodov/SDVG-TRAIN`.
**Ветка:** `lab/pr3-remediation-20261201` (на базе PR #3).
**Follow-up PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3 (stacked on PR #2).
**Статус:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `hard_candidate=false`, `calibration_control=true`.

## 1. Одной фразой

Source re-pin на MIT-совместимый `9ae9e32` выполнен и проверен; пять контрольных сценариев перегенерированы с **побайтно теми же** патчами; #17865 оформлен как `CALIBRATION_CONTROL`; bwrap negative controls реально подтвердили сетевую/файловую изоляцию. Focused native baseline и реальный Oracle исполнены на Node 22.22.0/yarn 4.18.1: Payment 65/66 (pinned test/source contradiction), workflow 35/39 (4 upstream skip), baseline-negative и CAS positive control подтверждены в UID/net/mount-separated sandbox с trusted verdict. Измеренный working set ≈2.9 GiB; 5–6 GB достижимы на `/tmp`, но не на `/home`.

## 2. Task 1 — MIT source re-pin

- Commit: `9ae9e32ca558d3a7985f2ec8f655ac182276a450`.
- Tree: `ab48769a7bf6ada3e29d21a51abf6b535d61e10e`.
- Date: `2026-11-24T20:12:55Z`; subject: `chore: license core packages under MIT only (#17990)`.
- Version: `2.23.0`.
- License: core MIT; Enterprise только `packages/modules/rbac/`, `packages/modules/providers/auth-oidc/`, `packages/modules/audit/` (3 пути вместо 53).
- Bug-closure blobs (`create-payment-session.ts`, `payment-module.ts`, `try-create-payment-session.ts`, payment spec, `acquire-lock.ts`) идентичны `542caefc`; upstream fix отсутствует.
- Dependency risk: 2.22.7 → 2.23.0; framework express 5 / connect-redis 11. Runtime revalidation обязательна.
- Историческая identity `542caefc` / `070638fa` / 2.22.7 сохранена в `historical/`.
- Отчёт: `docs/SOURCE_REPIN_9AE9E32_RU.md`; лицензия: `docs/LICENSE_SCOPE_RU.md`; пины: `SOURCE_PINS.json`.

**Проверка:** `scripts/prepare-sdvg-refs --check` даёт `IDENTITY_MATCH` для исторического и текущего `refs.json`; `base..ref` patch SHA-256 совпадают между `542caefc` и `9ae9e32`.

## 3. Task 2 — ресурсы

Измерено `scripts/resource-profile`:

| Параметр | Значение |
|---|---|
| Free `/` | 11 GiB во время native-прогона; `/home` — около 0.6 GiB |
| RAM available | 8.5 GiB при native-прогоне |
| Node | 22.19.0 (нужно ≥22.22.0) |
| Yarn | отсутствует |
| Redis | отсутствует |
| PostgreSQL 5432 | shared listener, не использовать |
| Docker | 29.1.3 / compose 5.0.0 |

- 5–6 GB decimal = 4.66–5.59 GiB; **не подтверждены**.
- Focused gate оставлен 8 GiB + 4 GiB RAM; Docker — 20 GiB. Снижать без измерения нельзя.
- `./scripts/source fetch` 01.12 упал на DNS `Could not resolve host: github.com`; checkout не создан; pin уже проверен через partial clone/GitHub raw.
- Medusa focused native: Payment 65/66 (единственное падение — pinned test/source contradiction в linkable-конфигурации), workflow-engine 35/39 при 4 намеренных upstream skip; реальный #17865 baseline-negative и positive control исполнены.
- Harness-тесты: **32/32 PASS**; Oracle adversarial: **25 report + 11 provenance + 6 model**.
- Исторический native 66/3 подтверждён по фактическому составу; точные 5 currency refs исполнены.
- Чужие Docker containers/images/volumes не удалялись.
- Отчёт: `docs/RESOURCE_PROFILE_RU.md`; evidence: `evidence/resource-profile-*`.

## 4. Task 3 — контрольный кандидат #17865

- Классификация: `CALIBRATION_CONTROL` + `ISSUE_DERIVED_ADAPTED_TASK`; не hard/pristine/unseen.
- `CONTROL_TASK_17865/CANDIDATE_TASK_EN.md` — нейтральная постановка с шестью обязательствами:
  1) valid association; 2) stale response; 3) retry/idempotency; 4) failure/cancellation/compensation; 5) DB/provider consistency; 6) guest compatibility.
- Без issue ID/URL, путей, lock/CAS-рецептов, hidden tests.
- Приватный baseline repro, Oracle, мутанты, preservation и tamper вынесены в отдельное рабочее пространство оценщика вне публичного репозитория; в SDVG-TRAIN их нет.
- `control-17865.json`, `READINESS_MATRIX.json`, `READINESS_MATRIX_RU.md` обновлены.
- Production fix, model run, full hidden Oracle, main A/B — **не выполнялись**.

## 5. Task 4 — изоляция

`isolation/verify_negative_controls.sh` (bwrap, netns/mount) фактически проверил:

- host имеет внешний TCP egress (`1.1.1.1:443`);
- внутри namespace внешний TCP/GitHub/search **заблокированы**;
- candidate source виден, `.git` отсутствует;
- private evaluator file и `/tmp/opencode` не смонтированы;
- source mount read-only; запись не проходит;
- `git rev-parse` в candidate mount не работает.

**RESULT=PASS.** Это локальный same-UID harness, не production sandbox. Production egress/gateway allowlist, separate UID и cgroup — `DESIGN ONLY`.
Отчёт: `isolation/README_RU.md`; пример nftables: `isolation/nftables.example`; лог: `evidence/isolation-negative-controls-20261201.log`.

## 6. PR и evidence

- Initial commit: `fb64a411ec14ee6d77fdfd748adc2a9e519c7d27`.
- PR #3: base `lab/preflight-evidence-20261130` (PR #2), head `lab/mit-repin-control-20261201`. Текущие commits/files/mergeable — в самом PR #3.
- CI PR #3: check-runs 0; GitHub Actions не настроены, 30/30 — локальный прогон.
- После merge PR #2 PR #3 нужно перенацелить на `main`.
- Evidence: `evidence/` + `SHA256SUMS`. Снимок PR в репозиторий не коммитится: он содержит устаревшие публичные метаданные и не является доказательством проверок.
- Все отчёты — на русском; candidate task — на английском (для arms), с русским README.

## 7. Что осталось заблокированным

1. Нет хоста ≥8 GiB free + ≥4 GiB RAM (focused) или ≥20 GiB + ≥4 GiB (Docker).
2. Node 22.22.0 / yarn 4.18.1 установлены и использованы для финального прогона.
3. Нет своего ephemeral PostgreSQL/Redis.
4. Реальный concurrency baseline и positive control исполнены; полный Docker baseline — `NOT_RUN`.
5. Oracle построен и исполнен; production isolation — `NOT_IMPLEMENTED`.
6. Full SDVG — `NOT_VERIFIED`; checkout/wheel/quota отсутствуют.
7. `source fetch` DNS-сбой — инфраструктурный, не pin.

## 8. Следующие шаги

1. Выделить хост и повторить `source fetch` → preflight → focused/full baseline; замерить peak disk/RSS/time.
2. Перепрогнать 66/3 и пять currency-контролей на `9ae9e32`; подтвердить dependency compatibility.
3. Реализовать baseline reproducer #17865 (fake provider + barriers) после approval.
4. Построить Oracle: baseline negative, lock positive, CAS positive, мутанты, guest/compensation.
5. Утвердить шесть публичных обязательств и Oracle scope.
6. Реализовать production isolation (netns/nftables/gateway, separate UID, cgroup) и повторить negative controls на реальном host.
7. Только затем — отдельное решение о calibration run; **не** main A/B.

**Итог:** инфраструктурная часть и контрольный кандидат подготовлены; hard-A/B по-прежнему не разрешён.
