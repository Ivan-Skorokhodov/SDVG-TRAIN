> **Исторический документ v8.** Актуальная remediation — `FINAL_V9_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`.

# Финальная remediation v8 — Medusa PR #3 / Oracle #17865

**Дата:** 02.12.2026
**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая reviewed-ревизия:** `f7cd2f9f2150d163e645abfd0cb21a45a48abc89` (v7)
**Новая ревизия:** tag `pr3-final-v8-20261202` (точный commit — цель тега; см. `PROVENANCE.json`).
**Core baseline:** `Davidmasle/sdvg` `b12ba8e1…` / `sdvg-core-v0.8.0`.
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

> Remediation, не независимая приёмка. Независимый reviewer v7 выявил F3 и residuals
> R1–R6; ниже исправления и повторные проверки. Финальный delta-review — отдельно.

---

## 1. F3 — PostgreSQL superuser из candidate mount — **закрыт**

Причина: candidate mount получал общий PostgreSQL socket с `local all all trust`;
можно было войти как `postgres`, читать БД других прогонов и выполнять
`COPY … TO PROGRAM`.

Решение v8:

- **per-run PostgreSQL container** на каждый прогон;
- `--network none`;
- `pg_hba.conf`: `local all all scram-sha-256` (host-линии тоже scram);
- `postgres` password — random per run, известен только supervisor;
- app role — owner только эфемерной БД; пароль только в candidate env;
- eval role — SELECT-only, пароль только у supervisor;
- `REVOKE CONNECT ON DATABASE postgres/template1 FROM PUBLIC`;
- `COPY … TO PROGRAM` для app role запрещён (`pg_execute_server_program` не выдан);
- `pg_database` в per-run cluster содержит только system + app DB.

Контроль `run_db_isolation_control.py` из **точного app mount**: **8/8 PASS**:

- `psql -U postgres` с неверным/пустым паролем → denied;
- app role → own DB OK;
- app role → `postgres` DB → `permission denied for database`;
- `COPY … TO PROGRAM` → `permission denied to COPY to or from an external program`;
- `pg_database` = `dbiso`, `postgres`, `template0`, `template1`;
- `NetworkMode=none`;
- `pg_hba` = scram, без `trust`.

---

## 2. Residuals R1–R6

| ID | Статус | Исправление / evidence |
|---|---|---|
| R1 direct `--candidate-package` copytree | **closed** | `safe_export.assert_safe_tree` + `safe_export` dist copy + trusted package.json; direct-package control 1/1 |
| R2 repo-local `core.fsmonitor` | **closed** | build git calls use `-c core.fsmonitor=false -c core.hooksPath=/dev/null`; build control 6/6 (fsmonitor marker absent) |
| R3 mutable trusted package.json | **closed** | runtime package.json from `git show <base>:packages/.../package.json` |
| R4 `tsc_rc=2` | **documented** | type-only errors; required dist emitted and runtime verified (`type_clean=false`) |
| R5 `evidence/v8/SHA256SUMS` | **closed** | evidence sums added |
| R6 non-actual probe paths | **closed** | probe checks `/app/oracle-v5/supervisor` etc.; real-mount control 9/9 |

---

## 3. Статусы v8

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

## 4. Exact-source controls (v8, per-run PG, narrow mount)

| Control | Verdict | Execution | child_rc |
|---|---|---|---|
| Baseline | `BASELINE_NEGATIVE_CONFIRMED` | `COMPLETED` | 0 |
| Positive | `CANDIDATE_PASS` | `COMPLETED` | 0 |
| Mutant db-only | `MUTANT_REJECTED` | `COMPLETED` | 0 |
| Mutant no-recovery | `MUTANT_REJECTED` | `COMPLETED` | 0 |

Core wrapper: positive 5/5 PASS; baseline concurrent FAIL; мутанты отклонены;
tamper evaluator/build → ERROR.

---

## 5. Host identity — BLOCKED_EXTERNAL

`newuidmap`/`newgidmap` отсутствуют; `sudo` требует пароль; `/etc/subuid`
`dav:100000:65536` есть. `HOST_IDENTITY_ISOLATION_VERIFIED=false`.

```bash
sudo apt-get update && sudo apt-get install -y uidmap
sudo useradd -m -s /bin/bash sdvg-candidate
sudo install -d -o sdvg-candidate -g sdvg-candidate /work
ORACLE_CANDIDATE_WRAPPER='["sudo","-u","sdvg-candidate","--"]' \
python3 run_independent_v5.py --mode candidate --candidate-package <pkg> --out <out>
```

---

## 6. Ограничения

1. `HOST_IDENTITY_ISOLATION_VERIFIED=false` (BLOCKED_EXTERNAL).
2. `UNTRUSTED_MODEL_EXECUTION_READY=false` (same-UID + in-band emulation residual).
3. Full monorepo tree `ab48769a` не пересобирался; exact — два package subtrees.
4. Full Docker/20 GiB `NOT_MET`.
5. Historical evaluator research disclosed.
6. #17865 — `REJECTED_AS_HARD`; Split Payments не реализовывался.

---

## 7. Delivery

PUBLIC: отчёты, статусы, source equivalence, candidate path, DB/build/mount
controls, Core wrapper contract, evidence без private source.
PRIVATE: `ORACLE_v8`, scoped candidate Git bundle, runtime recipe, full evidence.

`sha256sum -c SHA256SUMS` из корня каждого пакета.
