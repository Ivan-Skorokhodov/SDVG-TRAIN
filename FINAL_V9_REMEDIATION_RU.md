# Финальная remediation v9 — Medusa PR #3 / Oracle #17865

**Дата:** 02.12.2026
**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая reviewed-ревизия:** `f064267d6667d6034977bc1a015715319f77404f` (v8)
**Новая ревизия:** tag `pr3-final-v9-20261202` (точный commit — цель тега; см. `PROVENANCE.json`).
**Core baseline:** `Davidmasle/sdvg` `b12ba8e1…` / `sdvg-core-v0.8.0`.
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

> Remediation, не независимая приёмка. Независимый reviewer v8 дал
> `ACCEPT_WITH_DOCUMENTED_LIMITATIONS` с обязательной коррекцией R7;
> в v9 R7, R1b и R6b исправлены, затронутые evidence перегенерированы.

---

## 1. Ответ на findings reviewer v8

### R7 — evidence provenance mismatch — **закрыт**

Причина: shipped `run_build_escape_controls.py` в evaluator/PRIVATE был schema /7
(5 кейсов), а `evidence/v8` и матрица заявляли schema /8 с `FSMONITOR_DISABLED`.
Сам fsmonitor-фикс присутствовал, но evidence не соответствовал shipped evaluator.

Исправление v9:

- shipped `run_build_escape_controls.py` обновлён до schema /8 с кейсом
  `FSMONITOR_DISABLED`;
- build-escape перегенерирован **из shipped evaluator**: **6/6 PASS**, marker
  fsmonitor отсутствует;
- `evidence/v9` и матрица используют тот же evaluator manifest, что и wrapper plans.

### R1b — package root symlink не аудировался — **закрыт**

`safe_export.assert_safe_tree` теперь делает `lstat` самого корня: root-symlink
отклоняется; `run_independent_v5.py` аудирует `--candidate-package` **до**
`resolve()`. Direct-package control: **2/2 PASS** (dist symlink и root symlink).

### R6b — probe проверял не фактические пути — **закрыт/документирован**

Probe теперь проверяет candidate-visible observer/state пути (`/work/observer.sock`,
`/work/observer-state/state.sqlite`, `/app/observer*`, `/oracle*`, `/observer-state*`).
Структурное отсутствие подтверждается real-mount control **9/9**: весь `out`
(observer socket/state) не монтируется в `/app`. Self-report probe остаётся
кандидатским наблюдением, host-side доказательство — mount control.

---

## 2. Статусы v9

| Статус | Значение |
|---|---|
| `PROCESS_SEPARATION_IMPLEMENTED` | **true** |
| `HOST_IDENTITY_ISOLATION_VERIFIED` | **false — BLOCKED_EXTERNAL** |
| `COMBINED_FORGERY_REJECTED` | **true** (out-of-band/DB-only; in-band residual) |
| `ARBITRARY_CANDIDATE_PATH_IMPLEMENTED` | **true** |
| `EXACT_SOURCE_TREE_VERIFIED` | **true** (941/941 blobs; два package subtrees) |
| `CORE_0.8.0_CONTRACT_IMPLEMENTED` | **true** |
| `EVALUATOR_TAMPER_REJECTED` | **true** |
| `BUILD_ESCAPE_REJECTED` | **true** (6/6) |
| `DB_ISOLATION_VERIFIED` | **true** (8/8) |
| `REAL_BASELINE_VERIFIED` | **true** |
| `REAL_POSITIVE_VERIFIED` | **true** |
| `REAL_MUTANTS_REJECTED` | **true** |
| `UNTRUSTED_MODEL_EXECUTION_READY` | **false** |
| `TRUSTED_REVISION_CALIBRATION_READY` | true |
| `READY_FOR_AB` / `MAIN_AB_AUTHORIZED` | false / false |

---

## 3. Контроли v9

| Control | Результат |
|---|---|
| DB isolation (per-run PG, exact app mount) | **8/8 PASS** |
| Build escape (symlink/outDir/package.json/fsmonitor) | **6/6 PASS** |
| Direct package (dist symlink/root symlink) | **2/2 PASS** |
| Real v5 mount (no supervisor/observer/wrapper) | **9/9 PASS** |
| Protocol / isolation / execution | **20/20, 21/21, 13/13** |
| Symlink escape / harness / confidentiality | **8/8, 34/34, 3/3** |
| Combined forgery | **FABRICATION_REJECTED** |
| Evaluator/build tamper | **ERROR** |

Exact-source runs (per-run scram PostgreSQL, narrow mount):

| Candidate | Verdict | Execution | child_rc |
|---|---|---|---|
| Baseline `8601d1c` | `BASELINE_NEGATIVE_CONFIRMED` | `COMPLETED` | 0 |
| Positive `1f4f324` | `CANDIDATE_PASS` | `COMPLETED` | 0 |
| Mutant db-only `8c174cb` | `MUTANT_REJECTED` | `COMPLETED` | 0 |
| Mutant no-recovery `66b5549` | `MUTANT_REJECTED` | `COMPLETED` | 0 |

Core wrapper: positive 5/5 PASS; baseline concurrent FAIL; мутанты отклонены;
tamper evaluator/build → ERROR.

---

## 4. Exact source и ограничения

- upstream `medusajs/medusa@9ae9e32…`, tree `ab48769a…`;
- payment `2db3618a…`, core-flows `10ebed8f…`; **941/941** blob SHA;
- full monorepo tree `ab48769a` не пересобирался; остальной runtime —
  published `@medusajs/*@2.23.0`;
- `HOST_IDENTITY_ISOLATION_VERIFIED=false` (`BLOCKED_EXTERNAL`: uidmap/dedicated user);
- `UNTRUSTED_MODEL_EXECUTION_READY=false` (same-UID + in-band emulation residual);
- `tsc_rc=2` type-only errors документированы; required dist и runtime валидны;
- full Docker/20 GiB `NOT_MET`;
- #17865 — `REJECTED_AS_HARD`; Split Payments не реализовывался;
- историческое evaluator research раскрыто; history rewrite не выполнялся.

---

## 5. Delivery

PUBLIC: отчёты, статусы, source equivalence, candidate path, DB/build/mount/
direct controls, Core wrapper contract, evidence без private source.
PRIVATE: `ORACLE_v9`, scoped candidate Git bundle, runtime recipe, full evidence.

`sha256sum -c SHA256SUMS` из корня каждого пакета.
