> **Исторический документ v7.** Актуальная remediation — `FINAL_V8_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`.

# Финальная remediation v7 — Medusa PR #3 / Oracle #17865

**Дата:** 02.12.2026
**Репозиторий:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN
**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая reviewed-ревизия:** `6d076f7c3c968b074577550e382a831b9482768d` (v6.1)
**Новая ревизия:** tag `pr3-final-v7-20261202` (точный commit — цель тега; см. `PROVENANCE.json`).
**Core baseline:** `Davidmasle/sdvg` `b12ba8e1…` / `sdvg-core-v0.8.0`.
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

> Это remediation, не независимая приёмка. Независимый reviewer v6.1 выявил F1/F2;
> ниже — исправления и повторные проверки. Финальный delta-review — отдельно.

---

## 1. Ответ на findings независимого reviewer (v6.1)

### F1 — build на хосте / symlink / произвольный outDir — **исправлено**

`build_candidate.py` v7:

- `git archive` экспортирует кандидата в controller-owned `out/src`; **safe_export audit** отклоняет symlinks/special files до компиляции;
- `tsc` запускается **внутри bwrap**: source ro, node_modules ro, только `/work/out` writable, `unshare-net`, `cap-drop ALL`, cgroup/prlimit;
- `tsconfig` генерируется контроллером (absolute `rootDir`/`outDir`/`include`); кандидатский `tsconfig`/`_tsconfig.base.json` игнорируется;
- dist копируется через `safe_export` (symlink rejection);
- runtime `package.json` — trusted baseline, не candidate;
- alias `@services` и др. переписываются контроллером в собранном dist.

Контроли (`run_build_escape_controls.py`) — **5/5 PASS**:

- dist symlink → build rejected; host file not in packages;
- candidate absolute `outDir` → ignored; `/tmp/opencode/v7-hostwrite` absent;
- positive + dist symlink → rejected (нет 5/5 PASS);
- candidate `package.json` `main=/etc/hostname` → runtime package.json остаётся trusted `dist/index.js`.

### F2 — evaluator source в candidate mount — **исправлено**

- В `/app` монтируется narrow runtime: `app-host.js`, `jest.config.js`, `preload.js`, `config/`, `provider/`, `node_modules` (ro). **Нет** `supervisor/`, `observer.py`, `medusa_external_wrapper.py`, `build_candidate.py`.
- Probe проверяет фактические пути `/app/oracle-v5/supervisor`, `/app/oracle-v5/medusa_external_wrapper.py`, `/oracle/observer.sock`, `/observer-state/state.sqlite`.
- `run_v5_mount_control.py` использует **точные** `prepare_app_runtime` + `app_mount_args` из supervisor: **9/9 PASS** (supervisor/observer/wrapper absent; app host/node_modules present; inner uid 65534).

---

## 2. Статусы v7

| Статус | Значение |
|---|---|
| `PROCESS_SEPARATION_IMPLEMENTED` | **true** |
| `HOST_IDENTITY_ISOLATION_VERIFIED` | **false — BLOCKED_EXTERNAL** |
| `COMBINED_FORGERY_REJECTED` | **true** (out-of-band/DB-only; in-band residual) |
| `ARBITRARY_CANDIDATE_PATH_IMPLEMENTED` | **true** |
| `EXACT_SOURCE_TREE_VERIFIED` | **true** (941/941 blobs; два package subtrees) |
| `CORE_0.8.0_CONTRACT_IMPLEMENTED` | **true** |
| `EVALUATOR_TAMPER_REJECTED` | **true** |
| `BUILD_ESCAPE_REJECTED` | **true** |
| `REAL_BASELINE_VERIFIED` | **true** |
| `REAL_POSITIVE_VERIFIED` | **true** |
| `REAL_MUTANTS_REJECTED` | **true** |
| `UNTRUSTED_MODEL_EXECUTION_READY` | **false** |
| `TRUSTED_REVISION_CALIBRATION_READY` | true |
| `READY_FOR_AB` / `MAIN_AB_AUTHORIZED` | false / false |

---

## 3. Exact source и arbitrary candidate

- upstream: `medusajs/medusa@9ae9e32…`, tree `ab48769a…`;
- payment subtree `2db3618a…`, core-flows subtree `10ebed8f…`;
- **941/941** blob SHA совпали; package subtrees совпали с upstream tree;
- scoped candidate repo: baseline `8601d1c…`, positive `1f4f324…`, mutant-db-only `8c174cb…`, mutant-no-recovery `66b5549…`;
- `build_candidate.py` → isolated bwrap build → `run_independent_v5.py --candidate-package` → verdict;
- verdict связывает commit/tree/package subtrees/source+dist manifest/evaluator manifest/observer state.

Full monorepo tree `ab48769a` не пересобирался; exact — два exercised package subtrees; остальной runtime — published `@medusajs/*@2.23.0`.

---

## 4. Exact-source controls (v7, narrow mount)

| Control | Verdict | Execution | child_rc |
|---|---|---|---|
| Baseline | `BASELINE_NEGATIVE_CONFIRMED` | `COMPLETED` | 0 |
| Positive | `CANDIDATE_PASS` | `COMPLETED` | 0 |
| Mutant db-only | `MUTANT_REJECTED` | `COMPLETED` | 0 |
| Mutant no-recovery | `MUTANT_REJECTED` | `COMPLETED` | 0 |

Core wrapper per obligation: positive 5/5 PASS; baseline concurrent FAIL; мутанты
отклонены. Tamper evaluator/build manifest → ERROR.

---

## 5. Host identity — BLOCKED_EXTERNAL

`newuidmap`/`newgidmap` отсутствуют; `sudo` требует пароль; `/etc/subuid`
`dav:100000:65536` есть. User namespace uid 65534 маппится на host uid 1000.

```bash
sudo apt-get update && sudo apt-get install -y uidmap
ls -l /usr/bin/newuidmap /usr/bin/newgidmap
grep '^dav:' /etc/subuid /etc/subgid
sudo useradd -m -s /bin/bash sdvg-candidate
sudo install -d -o sdvg-candidate -g sdvg-candidate /work
ORACLE_CANDIDATE_WRAPPER='["sudo","-u","sdvg-candidate","--"]' \
python3 run_independent_v5.py --mode candidate --candidate-package <pkg> --out <out>
```

`--candidate-wrapper`/`ORACLE_CANDIDATE_WRAPPER` поддержан; без привилегий не
выполнялся.

---

## 6. Ограничения

1. `HOST_IDENTITY_ISOLATION_VERIFIED=false` (BLOCKED_EXTERNAL).
2. `UNTRUSTED_MODEL_EXECUTION_READY=false` (same-UID + in-band emulation residual).
3. Full monorepo tree `ab48769a` не пересобирался.
4. Full Docker/20 GiB `NOT_MET`.
5. Historical evaluator research disclosed.
6. #17865 — `REJECTED_AS_HARD`; Split Payments не реализовывался.

---

## 7. Delivery

PUBLIC: отчёты, статусы, source equivalence, candidate path, build/mount controls,
Core wrapper contract, evidence без private source.
PRIVATE: `ORACLE_v7` (supervisor, build_candidate, wrapper, app host), scoped
candidate Git bundle, runtime recipe, full evidence.

`sha256sum -c SHA256SUMS` из корня каждого пакета.
