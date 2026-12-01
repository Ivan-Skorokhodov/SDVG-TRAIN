# Итоговый отчёт: MIT re-pin, ресурсы, контроль #17865 и изоляция

**Дата:** 01.12.2026.
**Репозиторий:** `https://github.com/Ivan-Skorokhodov/SDVG-TRAIN`.
**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3.
**Статус:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `hard_candidate=false`, `calibration_control=true`.

## 1. Одной фразой

Source re-pin на MIT-совместимый `9ae9e32` проверен; пять контрольных сценариев перегенерированы с байтово теми же патчами; #17865 остаётся `CALIBRATION_CONTROL`. Focused native baseline и реальный Oracle исполнены на Node 22.22.0/yarn 4.18.1: Payment 65/66 (pinned test/source contradiction), workflow 35/39 (4 upstream skip), baseline-negative, CAS positive и два dangerous mutant подтверждены. Oracle v2 изолирует candidate build и runtime в bwrap, а trusted observer/verdict вынесены в SQLite вне candidate mount. Раскрытый ранее evaluator research считается постоянно раскрытым; public history не переписывалась.

## 2. Task 1 — MIT source re-pin

- Commit: `9ae9e32ca558d3a7985f2ec8f655ac182276a450`.
- Tree: `ab48769a7bf6ada3e29d21a51abf6b535d61e10e`.
- Date: `2026-11-24T20:12:55Z`; subject: `chore: license core packages under MIT only (#17990)`.
- Version: `2.23.0`.
- License: core MIT; Enterprise только `packages/modules/rbac/`, `packages/modules/providers/auth-oidc/`, `packages/modules/audit/` (3 пути вместо 53).
- Bug-closure blobs (`create-payment-session.ts`, `payment-module.ts`, `try-create-payment-session.ts`, payment spec, `acquire-lock.ts`) идентичны `542caefc`; публичного upstream fix нет.
- Dependency risk: 2.22.7 → 2.23.0; framework express 5 / connect-redis 11. Runtime revalidation выполнена.
- Историческая identity `542caefc` / `070638fa` / 2.22.7 сохранена в `historical/`.
- Отчёт: `docs/SOURCE_REPIN_9AE9E32_RU.md`; лицензия: `docs/LICENSE_SCOPE_RU.md`; пины: `SOURCE_PINS.json`.

**Проверка:** `scripts/prepare-sdvg-refs --check` даёт `IDENTITY_MATCH` для исторического и текущего `refs.json`; `base..ref` patch SHA-256 совпадают между `542caefc` и `9ae9e32`. Git diff config закреплён (`core.abbrev=8`), поэтому recorded patch SHA воспроизводим.

## 3. Task 2 — ресурсы и baseline

| Параметр | Значение |
|---|---|
| Node / Yarn | 22.22.0 / 4.18.1 |
| PostgreSQL / Redis | ephemeral 17 / 7.4; shared 5432 не использовался |
| Working set | ≈2.9 GiB (source+dist 1.6, yarn cache 0.73, images 0.57) |
| Oracle peak RSS | 855.2 MiB |
| Payment / Workflow suites | 65/66 (1 upstream contradiction), 35/39 (4 upstream skip, 0 fail) |
| Currency controls | 5 exact refs + masked-base-test исполнены |
| Harness | **32/32 PASS** |

- Focused gate оставлен 8 GiB + 4 GiB RAM; Docker gate 20 GiB. Full Docker/monorepo profile — `NOT_RUN`.
- Payment failure — pinned test/source contradiction, не окружение; 66/66 не заявляется.
- Чужие Docker containers/images/volumes не удалялись.
- Отчёт: `docs/RESOURCE_PROFILE_RU.md`; evidence: `evidence/resource-profile-*`, `evidence/runtime-verification-20261201.json`.

## 4. Task 3 — контрольный кандидат #17865

- Классификация: `CALIBRATION_CONTROL` + `ISSUE_DERIVED_ADAPTED_TASK`; не hard/pristine/unseen.
- `CONTROL_TASK_17865/CANDIDATE_TASK_EN.md` — нейтральная постановка с шестью обязательствами: valid association, stale response, retry/idempotency, failure/cancellation/compensation, DB/provider consistency, guest compatibility.
- Без issue ID/URL, путей, lock/CAS-рецептов, hidden tests.
- Приватный baseline repro, Oracle, мутанты, preservation и tamper вынесены в отдельное рабочее пространство оценщика вне публичного репозитория; в SDVG-TRAIN их нет.
- Ранее опубликованный evaluator research признан постоянно раскрытым (`docs/EVALUATOR_DISCLOSURE_RU.md`); history rewrite без отдельной авторизации не выполнялся.
- Production fix, model run, full hidden Oracle, main A/B — **не выполнялись**.

## 5. Task 4 — изоляция Oracle v2

- Candidate `git archive` и build выполняются в bwrap user/net/mount sandbox; build scripts не видят `/tmp/opencode`, supervisor, observer state или private evaluator.
- Candidate runtime — отдельный bwrap с read-only candidate/evaluator, writable только `/work`, `unshare-net`, PostgreSQL app DB только через Unix socket.
- Provider state, scenario records и event log — в evaluator-owned SQLite вне candidate mount; candidate получает только Unix socket.
- Вердикт считает trusted supervisor по observer SQLite; child Jest и candidate app DB не являются verdict source.
- Negative controls: **14 runtime + 7 build PASS**. Build escape probe отклонён (ENOENT на host path); verdict-manipulation probe записал fake rows в app DB, но verdict остался `CANDIDATE_FAIL`.
- Standalone Jest report verifier классифицирован как `DIAGNOSTIC_ONLY`; он не используется как trust boundary.
- Остаточное ограничение: same-UID host; production separate UID/host, cgroup и gateway allowlist — `DESIGN ONLY`.

## 6. PR и evidence

- Initial commit: `fb64a411ec14ee6d77fdfd748adc2a9e519c7d27`.
- PR #3: base `main`, head `lab/mit-repin-control-20261201`; финальный head и package SHA фиксируются в handoff.
- CI PR #3: check-runs 0; GitHub Actions не настроены; harness — локальный прогон.
- Evidence: `evidence/` + `SHA256SUMS`; public evidence не содержит positive patch, expected outputs, mutant source или private evaluator.
- Все отчёты — на русском; candidate task — на английском (для arms), с русским README.

## 7. Остаточные блокеры

1. Full Docker/monorepo профиль ≥20 GiB не подтверждён; focused native и Oracle выполнены.
2. Production isolation с отдельным host UID/host и gateway allowlist — `DESIGN ONLY`.
3. Historical evaluator plan остаётся публично раскрытым; history rewrite требует отдельной авторизации владельца.
4. Full SDVG — `NOT_VERIFIED`; checkout/wheel/quota отсутствуют.
5. Owner approval публичной задачи, Oracle scope и Split contract — вне этого PR.

## 8. Следующие шаги

1. Для production isolation — отдельный host UID/host, cgroup и gateway allowlist; повторить negative controls на реальном arm host.
2. Owner sign-off публичной задачи и Oracle scope.
3. Отдельное решение о calibration run; **не** main A/B без нового независимого acceptance.

**Итог:** инфраструктурная часть и контрольный кандидат подготовлены; hard-A/B по-прежнему не разрешён.
