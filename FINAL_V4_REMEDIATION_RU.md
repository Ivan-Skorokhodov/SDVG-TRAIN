> **Исторический документ v4.** Актуальная remediation — `FINAL_V5_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`.

# Финальная remediation PR #3 — Medusa lab / Oracle #17865 (v4)

**Дата:** 01.12.2026
**Репозиторий:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN
**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Reviewed head (v3):** `33c7427d656bb8651324ee6d84b6f708ee770346`
**Новая ревизия:** tag `pr3-final-v4-20261201` (точный commit — цель аннотированного тега; см. `PROVENANCE.json` пакета и GitHub).
**Upstream source pin:** Medusa `9ae9e32ca558d3a7985f2ec8f655ac182276a450` / tree `ab48769a7bf6ada3e29d21a51abf6b535d61e10e` (2.23.0).
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

> Это remediation, а не независимая приёмка. Независимая приёмка v4 не выполнялась и не заявляется.
> #17865 не переоткрывался; квалификация остаётся `REJECTED_AS_HARD` / `CALIBRATION_CONTROL`.
> Split Payments не реализовывался; coding models не запускались; PR не мержился.

---

## 0. Итог

| Finding | Статус v4 |
|---|---|
| **B1 — BLK-ORACLE-FAILOPEN** | Код исправлен, 13/13 regression controls PASS. Positive rerun на Medusa **NOT_RUN** (нет pinned checkout/node_modules/PG). |
| **B2 — BLK-ISO-COPYTREE-SYMLINK** | Закрыт кодом и контролем: in-place build tree без host-copy; 8/8 symlink controls PASS; исходная auditor-проба воспроизведена и отклонена. |
| **B3 — BLK-OBSERVER-CANDIDATE-TRUST** | **Частично**: admin/provider capabilities разделены, admin вынесен в supervisor, app DB — least-privilege, verdict внешний. Но combined control показывает **RESIDUAL_FORGERY_POSSIBLE**: provider capability + запись в app DB всё ещё достаточны для фабрикации. Полное закрытие требует process/UID-separated module host. |

Отдельные readiness-статусы:

- `TRUSTED_REVISION_CALIBRATION_READY = true` (с условием: выполнить чистый v4 positive rerun до следующей scored-калибровки).
- `UNTRUSTED_MODEL_EXECUTION_READY = false` (B3 residual; same-process boundary).
- `READY_FOR_AB = false`, `MAIN_AB_AUTHORIZED = false`.

---

## 1. B1 — fail-open вердикт

### Что изменено

- Добавлен `supervisor/execution_gate.py`: execution-completeness отделён от behavioral verdict.
- `CANDIDATE_PASS` теперь требует одновременно:
  - `child_rc == 0`;
  - `jest.success == true`;
  - ровно 5 обязательных assertion identities, без дублей/пропусков/лишних;
  - `numTotalTests == 5`, `numPassedTests == 5`, `numFailedTests == 0`, `numPendingTests == 0`;
  - отсутствие timeout/OOM/sandbox-признаков;
  - все независимые behavioral obligations выполнены.
- Jest success — условие полноты исполнения, **не** behavioral verdict.
-Infrastructure failures (timeout, OOM, sandbox, DB read failure) → `NOT_VERIFIED` с явной причиной, **не** `CANDIDATE_FAIL`.
- Genuine behavioral failures (failed assertions с точными identities или невыполненные observations) → `CANDIDATE_FAIL`.
- Baseline и mutant получили отдельные fail-closed ветки; инфраструктурный сбой мутанта не считается rejection.

### WebAssembly teardown OOM

Смягчение (не подтверждено rerun’ом):

- `node --expose-gc` + `NODE_OPTIONS=--max-old-space-size=6144`;
- runtime cgroup `MemoryMax=12G` (настраивается `ORACLE_RUNTIME_MEM`);
- `global.gc()` в teardown теперь реально доступен;
- child timeout и OOM signatures классифицируются отдельно.

**Статус:** `MITIGATED_PENDING_RERUN`. Без pinned Medusa окружения нельзя утверждать, что OOM устранён, поэтому положительный контроль не объявляется PASS.

### Regression controls (`run_execution_controls.py`) — 13/13 PASS

Покрыто: clean completion; nonzero child exit; interrupted/timeout; teardown failure; OOM; точная v3 positive-форма (должна давать `NOT_VERIFIED`, не PASS); поддельные diagnostic reports (wrong names, duplicates, zero tests); genuine behavioral failure; completed execution с failed observations; baseline negative; mutant с инфраструктурным сбоем (не rejection).

---

## 2. B2 — host-side symlink dereference

### Что изменено

- Удалён `shutil.copytree(src, candidate)` после build.
- Sandbox build tree (`/work/src`) **является** candidate tree; host-side recursive copy отсутствует.
- Enterprise-only модули удаляются in-place.
- Добавлен `supervisor/safe_export.py`:
  - `scan_tree` через `lstat`, без follows;
  - `assert_safe_tree` / `safe_export` отклоняют symlinks, special files, traversal, non-regular entries;
  - копирование через `O_NOFOLLOW` + `fstat` (TOCTOU-safe);
  - `audit_runtime_tree` отклоняет любой внешний symlink в candidate tree; trusted `node_modules` исключается отдельно.
- `node_modules` проверяется на symlink/non-dir до build.
- Runtime tree audit пишется в `candidate_tree_audit.json`.

### Контроль (`run_symlink_escape_control.py`) — 8/8 PASS

Воспроизведена исходная auditor-проба: symlink на host-private marker и `/etc/hostname`; `safe_export` отклоняет, marker не попадает в dest. Отдельно: `/home` symlink, traversal, FIFO, trusted dependency path, clean export.

---

## 3. B3 — candidate-controlled observation boundary

### Что изменено

- **Capability split:** observer принимает admin ops (`arm`, `mark_stale`, `fail_next`) только с admin capability; provider ops (`create`, `delete`, `initiate`) — только с provider capability.
- **Admin capability не попадает в child env.** Supervisor arms все сценарии до старта child.
- **Внешняя оркестрация:** `ScenarioOrchestrator` в supervisor наблюдает trusted observer store и выполняет `mark_stale`/`fail_next` сам; child получает только timing-сигналы через `/work/.oracle/*` (не verdict facts).
- **App DB least privilege:** app role — owner только эфемерной БД (DDL для своих миграций), без SUPERUSER/CREATEDB/CREATEROLE и без доступа к другим БД. Supervisor читает через отдельную SELECT-only роль.
- **Evidence separation:** authoritative evidence — observer SQLite event log вне candidate mount; app DB помечена как candidate-writable state, а не как intrinsically trusted.
- Verdict по-прежнему формируется supervisor’ом вне child; child не может submit verdict/record.

### Что НЕ закрыто (честно)

Combined control (`run_combined_forgery_control.py`) показывает:

- record/verdict/unauthorized scenario — rejected;
- provider capability не может administрировать сценарии — rejected;
- DB-only forgery — rejected (нет observer events);
- observer-only forgery — rejected (нет DB rows);
- **combined provider events + matching app DB rows — PASS (RESIDUAL).**

То есть candidate, у которого есть provider capability и запись в app DB, всё ещё может сфабриковать полный observation set. Это не «superficial protocol hardening»: admin-слой действительно вынесен, но provider capability и app DB остаются в том же процессе, что и candidate-код.

**Причина:** Medusa загружает payment module в тот же Node-процесс, что и provider/observer client. Любой секрет/credential, доступный provider’у, доступен candidate-коду. Единственное полное решение — вынести candidate-код в отдельный процесс/UID (module host) или использовать provider event source, недоступный candidate.

**Точная missing capability:** process/UID-separated candidate module host (или отдельный VM) с узким RPC, в котором trusted app/provider/observer не разделяют адресное пространство с candidate; плюс dedicated host user/VM и observer socket, недоступный candidate.

**Deployment procedure (кратко):**

1. Создать `sdvg-candidate` (или отдельный VM) и `sdvg-evaluator`.
2. Запускать candidate module host под `sdvg-candidate` (systemd `User=`, `setpriv`, или VM); без доступа к evaluator/observer socket и private paths.
3. Trusted app/provider/observer — под `sdvg-evaluator`; observer socket `0600`, owner `sdvg-evaluator`.
4. RPC между app и module host — только payment service methods, schema-validated, без произвольного доступа к observer/DB admin.
5. Pre-migrate ephemeral DB как owner; app role — DML-only; evaluator — SELECT-only; observer store — отдельный SQLite/сервис.
6. Повторить combined control: candidate не может вызвать observer напрямую → fabricated provider events невозможны; DB-only rows не проходят observer checks.

**Статус B3:** `PARTIALLY_CLOSED_BLOCKED_EXTERNAL`; `b3_closed=false`; `UNTRUSTED_MODEL_EXECUTION_READY=false`.

---

## 4. Выполненные проверки (реальные)

| Проверка | Результат |
|---|---|
| Execution gate regression controls | **13/13 PASS** |
| Protocol controls v4 (включая capability split) | **20/20 PASS** |
| Isolation controls | **21/21 PASS** |
| Symlink escape controls | **8/8 PASS** |
| Combined forgery control | **RESIDUAL_FORGERY_POSSIBLE** (B3 не закрыт) |
| Harness (repo) | **34/34 PASS** |
| Public confidentiality | **3/3 PASS** |
| Build escape | REJECTED (`ENOENT`, host marker absent) |
| Observer state / verdict integrity | event counts и SHA сверены |

## 5. Что НЕ выполнялось

- Полный v4 positive/baseline/mutant rerun на Medusa — **NOT_RUN** (нет pinned checkout, node_modules, PG Unix socket).
- Проверка, что WebAssembly teardown OOM действительно устранён — **NOT_RUN** (следствие).
- Combined control на реальном Medusa — **NOT_RUN** (self-contained control выполнен; residual подтверждён логикой observer/verdict).
- Upstream Payment/Workflow suites не перезапускались. **Payment сохранён: 65 PASS / 1 FAIL; Workflow 35/0/4.**

## 6. Readiness

- `TRUSTED_REVISION_CALIBRATION_READY = true` при условии выполнения чистого v4 positive rerun до следующей scored-калибровки.
- `UNTRUSTED_MODEL_EXECUTION_READY = false`.
- `READY_FOR_AB = false`; `MAIN_AB_AUTHORIZED = false`; `production_trust = false`.
- H07 = `PARTIAL_PASS` (focused runtime PASS; full Docker/20 GiB `NOT_MET`).
- #17865 = `REJECTED_AS_HARD`, `CALIBRATION_CONTROL`.

## 7. Delivery

PUBLIC package: этот отчёт, machine-readable summaries, v4 controls, updated handoff/readiness. Без evaluator source, tokens, patches и private details.
PRIVATE package: полный `ORACLE_v4/`, patches, raw controls и historical v3 evidence (retained).

Проверка пакетов: `sha256sum -c SHA256SUMS` из корня каждого пакета.
