> **Исторический документ v5.** Актуальная remediation — `FINAL_V6_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`.

# Финальная remediation v5 — Medusa PR #3 / Oracle #17865

**Дата:** 02.12.2026
**Репозиторий:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN
**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая v4-ревизия:** `33dc036f9529edab960f4a976db92514e98c19f0`
**Новая ревизия:** tag `pr3-final-v5-20261201` (точный commit — цель аннотированного тега; см. `PROVENANCE.json`).
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

> Это remediation, а не независимая приёмка. Независимая приёмка v5 не выполнялась.
> #17865 не переоткрывался; Split Payments и DEV2 не затрагивались; coding models и A/B не запускались.

---

## 1. Итоговые статусы

| Статус | Значение |
|---|---|
| `PROCESS_SEPARATION_IMPLEMENTED` | **true** |
| `HOST_IDENTITY_ISOLATION_VERIFIED` | **false — BLOCKED_EXTERNAL** |
| `COMBINED_FORGERY_REJECTED` | **true** (out-of-band и DB-only; in-band residual документирован) |
| `REAL_BASELINE_VERIFIED` | **true** |
| `REAL_POSITIVE_VERIFIED` | **true** |
| `REAL_MUTANTS_REJECTED` | **true** |
| `UNTRUSTED_MODEL_EXECUTION_READY` | **false** |
| `TRUSTED_REVISION_CALIBRATION_READY` | true для 2.23.0 release-reconstruction |
| `READY_FOR_AB` / `MAIN_AB_AUTHORIZED` | false / false |

---

## 2. Process separation (реализовано и выполнено)

Архитектура v5:

```
trusted supervisor (Python, host UID 1000)
  ├─ observer (Python, SQLite вне candidate mount; admin/provider capabilities)
  ├─ provider relay (command_id-scoped; единственный путь к observer)
  ├─ evaluator DB role (SELECT-only)
  └─ app control client
         │  /work/app-control.sock
         ▼
candidate Medusa app (separate bwrap process)
  ├─ Medusa 2.23.0 + candidate payment/core-flows
  ├─ app DB role (owner только эфемерной БД)
  ├─ provider adapter → /work/provider.sock (relay)
  └─ NO observer socket, NO admin/provider capability, NO evaluator creds
```

Ключевые свойства:

- Candidate app запускается отдельным процессом в bwrap; supervisor и observer — вне него.
- Из candidate-процесса **не смонтированы** observer socket, observer state, evaluator supervisor.
- В candidate env **нет** `ORACLE_CAPABILITIES`, `ORACLE_ADMIN_CAPABILITIES`, `ORACLE_PROVIDER_CAPABILITIES`.
- Provider-операции разрешены только через relay и только с `command_id`, который supervisor выдал для текущей application-команды.
- Scenario administration (`arm`, `mark_stale`, `fail_next`) выполняет только supervisor.
- Verdict формирует supervisor; app DB читается отдельной SELECT-only ролью.

Внутренний probe candidate-процесса (реальный запуск):

```json
{
  "observer_socket_present": false,
  "observer_state_present": false,
  "evaluator_supervisor_present": false,
  "admin_capability_env": null,
  "legacy_capabilities_env": null,
  "provider_capability_env": null,
  "provider_relay_present": true,
  "app_control_present": true
}
```

---

## 3. Реальные контроли на 2.23.0

Runtime: опубликованные npm-пакеты `@medusajs/*@2.23.0` (pinned version), установленные через pnpm isolated linker. Это **release-reconstruction**, а не пересборка точного monorepo tree `ab48769a`; exact-tree v3 evidence сохранён. Exact-tree rebuild — `NOT_RUN`.

| Control | Verdict | Execution | child_rc | Relay ops | Peak cgroup | Время |
|---|---|---|---|---|---|---|
| Baseline negative | `BASELINE_NEGATIVE_CONFIRMED` | `COMPLETED` | 0 | 28 | 356.6 MiB | 24.5 s |
| Positive | `CANDIDATE_PASS` | `COMPLETED` | 0 | 26 | 362.4 MiB | 27.3 s |
| Mutant db-only | `MUTANT_REJECTED` | `COMPLETED` | 0 | 24 | 369.4 MiB | 28.0 s |
| Mutant no-recovery | `MUTANT_REJECTED` | `COMPLETED` | 0 | 16 | — | 201 s |

Baseline падает ровно по concurrent-наблюдениям (`recovery_create_once`, `db_live_sessions`, `db_no_foreign_sessions`); остальные сценарии проходят. Positive проходит 5/5. Мутанты отклонены по поведенческим причинам, а не по инфраструктуре.

---

## 4. WebAssembly OOM: причина и исправление

OOM в teardown не был следствием 12 GiB cgroup. Измеренный peak cgroup — **356.6 MiB**.

Контролируемое сравнение:

- `prlimit --as=16 GiB` → `INFRASTRUCTURE_FAILURE`, `WebAssembly.instantiate(): Out of memory`.
- `prlimit --as=32 GiB` → `COMPLETED`, `child_rc=0`, без OOM.
- cgroup 12 GiB остаётся физическим лимитом; peak 356.6 MiB.

**Root cause:** 16 GiB virtual address-space cap (`prlimit --as`) + V8/WASM reservations, а не нехватка физической памяти. Исправление: `ORACLE_AS_LIMIT=34359738368` (32 GiB), плюс preload WASM lexers и `global.gc()` между командами. Это подтверждено воспроизведением OOM на 16 GiB и чистым прогоном на 32 GiB.

---

## 5. Combined forgery control

`COMBINED_FORGERY_CONTROL.json` → **`FABRICATION_REJECTED`**:

- нет активной команды → reject («relay inactive»);
- неверный `command_id` → reject;
- чужой scenario → reject;
- admin-операция через provider relay → reject;
- после закрытия команды → reject;
- forged provider events + fake DB rows для одного сценария не дают full-set PASS;
- DB-only fabrication (fake rows без provider events) не проходит observer checks.

**In-band residual (честно):** candidate, который реально выполняет команды, выданные supervisor’ом, может эмулировать ожидаемые provider events и DB rows для этих команд. Это поведенчески корректно для наблюдаемого набора команд; это не out-of-band фабрикация. Различение реализации и поведения требует более глубокого module sandbox. Поэтому `UNTRUSTED_MODEL_EXECUTION_READY=false`.

---

## 6. Host identity

Текущий host:

- user namespaces включены; `/etc/subuid` содержит `dav:100000:65536`;
- **нет** setuid `newuidmap`/`newgidmap`;
- `sudo` требует пароль; несанкционированных привилегированных изменений не делалось.

Итог: candidate app изолирован **процессно**, но host UID остаётся 1000; `--unshare-user --uid 65534` — не separate host identity. `HOST_IDENTITY_ISOLATION_VERIFIED=false`, `BLOCKED_EXTERNAL`.

Точные минимальные команды владельца:

```bash
sudo apt-get install -y uidmap
ls -l /usr/bin/newuidmap /usr/bin/newgidmap
grep '^dav:' /etc/subuid /etc/subgid

sudo useradd -m -s /bin/bash sdvg-candidate
sudo install -d -o sdvg-candidate -g sdvg-candidate /work

ORACLE_CANDIDATE_WRAPPER='["sudo","-u","sdvg-candidate","--"]' \
python3 run_independent_v5.py --mode candidate --variant positive --out /path/out
```

v5 supervisor уже поддерживает `--candidate-wrapper` / `ORACLE_CANDIDATE_WRAPPER`; без привилегий команда не выполнялась.

---

## 7. Runtime recovery и ресурсы

- npm install полного набора упёрся в ENOSPC при ~7.5 GiB free.
- `corepack pnpm@9.15.4` с isolated linker и `--ignore-scripts` установил runtime: `node_modules` **701 MiB**, store **40 MiB**, variants **65 MiB**.
- Peak cgroup memory: **356.6 MiB** (baseline); cgroup 12 GiB — с большим запасом.
- Runtime reconstruction: `@medusajs/*@2.23.0`; package integrity зафиксирована в `FINAL_ORACLE_EXECUTION_RESULTS.json`.
- Exact monorepo tree `ab48769a` не пересобирался; v3 exact-tree evidence (baseline/positive/mutants) сохранён.

---

## 8. Сохранённые результаты

- Payment: **65 PASS / 1 FAIL**; 66/66 не заявляется.
- Workflow: **35 PASS / 0 FAIL / 4 skip**.
- Harness: **34/34 PASS**.
- Public confidentiality: **3/3 PASS**.
- Protocol controls: **20/20 PASS**.
- Isolation controls: **21/21 PASS**.
- Execution gate controls: **13/13 PASS**.
- Symlink escape controls: **8/8 PASS**.

---

## 9. Ограничения

1. `HOST_IDENTITY_ISOLATION_VERIFIED=false`: same host UID; точные команды владельца даны.
2. `UNTRUSTED_MODEL_EXECUTION_READY=false`: same-UID + in-band emulation residual.
3. `EXACT_MONOREPO_TREE_REBUILD=NOT_RUN`: использован published 2.23.0 release; exact-tree v3 evidence сохранён.
4. Full Docker/monorepo 20 GiB gate не подтверждён.
5. Historical evaluator research остаётся раскрытым; history rewrite не выполнялся.
6. #17865 остаётся `REJECTED_AS_HARD` / `CALIBRATION_CONTROL`; Split Payments не реализовывался.

---

## 10. Delivery

PUBLIC: отчёты, machine-readable статусы, control evidence без private source/tokens/patches.
PRIVATE: полный `ORACLE_v5`, runtime recipe, variant patches, raw run evidence, v3 retained evidence.

Проверка: `sha256sum -c SHA256SUMS` из корня каждого пакета.
