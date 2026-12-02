> **Исторический документ v6.** Актуальная remediation — `FINAL_V7_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`.

# Финальная remediation v6 — Medusa PR #3 / Oracle #17865

**Дата:** 02.12.2026
**Репозиторий:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN
**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая v5-ревизия:** `1307b953617f0ccb0f07a9f7f68eefca25796dda`
**Новая ревизия:** tag `pr3-final-v6-20261202` (точный commit — цель аннотированного тега; см. `PROVENANCE.json`).
**SDVG Core baseline:** `Davidmasle/sdvg` main `b12ba8e1d13fe6ddd332215a585ceae9c5a7d7b2`, tag `sdvg-core-v0.8.0`.
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

> Это remediation, а не независимая приёмка. Независимый reviewer запускается отдельно.
> Split Payments и квалификация не переоткрывались; model experiments и A/B не запускались.

---

## 1. Итоговые статусы

| Статус | Значение |
|---|---|
| `PROCESS_SEPARATION_IMPLEMENTED` | **true** |
| `HOST_IDENTITY_ISOLATION_VERIFIED` | **false — BLOCKED_EXTERNAL** |
| `COMBINED_FORGERY_REJECTED` | **true** (out-of-band/DB-only; in-band residual) |
| `ARBITRARY_CANDIDATE_PATH_IMPLEMENTED` | **true** |
| `EXACT_SOURCE_TREE_VERIFIED` | **true** для двух exercised package subtrees |
| `CORE_0.8.0_CONTRACT_IMPLEMENTED` | **true** |
| `EVALUATOR_TAMPER_REJECTED` | **true** |
| `REAL_BASELINE_VERIFIED` | **true** |
| `REAL_POSITIVE_VERIFIED` | **true** |
| `REAL_MUTANTS_REJECTED` | **true** |
| `UNTRUSTED_MODEL_EXECUTION_READY` | **false** |
| `TRUSTED_REVISION_CALIBRATION_READY` | true |
| `READY_FOR_AB` / `MAIN_AB_AUTHORIZED` | false / false |

---

## 2. Arbitrary candidate evaluation

Реализован controller-owned путь:

```
Git snapshot --build_candidate.py--> payment/core-flows dist
             --run_independent_v5.py (process-separated app + relay)--> verdict
```

`build_candidate.py`:

- принимает `--repo`, `--ref`, `--base`, `--out`;
- проверяет `git rev-parse commit/tree`, clean worktree и `merge-base --is-ancestor` проверенного baseline;
- экспортирует кандидата через `git archive` в изолированный build-каталог;
- компилирует `@medusajs/payment` и `@medusajs/core-flows` (tsc 5.9.3 + tsc-alias);
- проверяет наличие обязательных dist-файлов;
- фиксирует commit, tree, package subtree SHAs, source manifest SHA, dist manifest SHA;
- запрещает запуск, если dist manifest не совпадает с controller build manifest.

Verdict связывает: candidate commit/tree, package subtree SHAs, source manifest,
dist manifest, evaluator manifest, observer state и behavioral observations.

### Exact source

Для двух exercised packages восстановлен точный pinned source:

- upstream: `medusajs/medusa` commit `9ae9e32…`, tree `ab48769a…`;
- `packages/modules/payment` subtree = `2db3618a553bea5cdcae068edce11604c04e56f5`;
- `packages/core/core-flows` subtree = `10ebed8ff5018ba343784d6a4858f25a9b6b0fe0`;
- 945/945 blob SHA совпали; Git trees пересобраны bottom-up и совпали с upstream.

Локальный baseline commit `8601d1c…` содержит эти точные package subtrees.
Positive/mutant — реальные Git-потомки baseline:

| Candidate | Commit | Tree |
|---|---|---|
| baseline | `8601d1c24681a8df29c8c5cb3abbc38f45946190` | `0594fb847e658f9041115ade75b696664e817703` |
| positive | `1f4f32466c3af00a8e61be612f7f6c992abd043a` | `deb9614829cd163ebacd95761db1782e59409830` |
| mutant db-only | `8c174cb598ec174270febf8ed961bc86e0d38233` | `3b43f12ae9fba1c6799c9a821cdb32ae4fbb85cb` |
| mutant no-recovery | `66b55497ff0b787edcfe833676aff13d5b31c538` | `be18d2934c5f04cbb84e481da90230fc18dc7423` |

**Оговорка:** полный monorepo tree `ab48769a` не пересобирался. Точными
являются два exercised package subtrees; остальной runtime — опубликованный
`@medusajs/*@2.23.0` dependency closure. Это не выдаётся за full-tree verification.

---

## 3. Core 0.8.0 integration

Реализован `medusa_external_wrapper.py` по контракту
`docs/dev3_security_remediation/MEDUSA_EXTERNAL_ORACLE_CONTRACT.md`:

- controller-owned plan и evaluator digest;
- проверка evaluator manifest, candidate commit/tree, build manifest;
- запуск v5 process-separated Oracle;
- ровно одна JSON-строка на каждое obligation:
  `{"obligation_id": "...", "verdict": "PASS|FAIL|ERROR", "observed": {...}}`.

Пример mapping: `17865-concurrent`, `17865-idempotent`, `17865-failure`,
`17865-genuine`, `17865-guest`.

`authority_class=INDEPENDENT_BEHAVIORAL`; кандидат не выбирает wrapper, план,
evaluator, digest, обязательства или verdict. Второй lifecycle/acceptance store
не вводится.

---

## 4. Isolation

Process separation сохранена v5:

- candidate app — отдельный bwrap-процесс;
- supervisor/observer — вне него;
- candidate не имеет observer socket, observer state, admin/provider capability,
  evaluator credentials;
- provider-операции идут только через command_id-scoped relay;
- app DB — least-privilege role; evaluator — SELECT-only role.

Внутренний probe candidate-процесса:

```json
{"observer_socket_present": false, "observer_state_present": false,
 "evaluator_supervisor_present": false, "admin_capability_env": null,
 "legacy_capabilities_env": null, "provider_capability_env": null,
 "provider_relay_present": true, "app_control_present": true}
```

### Host identity — BLOCKED_EXTERNAL

На хосте нет setuid `newuidmap`/`newgidmap`; `sudo` требует пароль;
`/etc/subuid`/`subgid` для `dav` есть (`100000:65536`). User namespace
внутри показывает uid 65534, но host uid остаётся 1000 — это не separate host
identity.

Точные минимальные команды владельца:

```bash
sudo apt-get update && sudo apt-get install -y uidmap
ls -l /usr/bin/newuidmap /usr/bin/newgidmap
grep '^dav:' /etc/subuid /etc/subgid

sudo useradd -m -s /bin/bash sdvg-candidate
sudo install -d -o sdvg-candidate -g sdvg-candidate /work

ORACLE_CANDIDATE_WRAPPER='["sudo","-u","sdvg-candidate","--"]' \
python3 run_independent_v5.py --mode candidate --candidate-package <pkg> --out <out>
```

`--candidate-wrapper`/`ORACLE_CANDIDATE_WRAPPER` уже поддерживается; без
привилегий не выполнялось.

---

## 5. Verification

### Exact-source controls (same candidate path)

| Control | Verdict | Execution | child_rc |
|---|---|---|---|
| Baseline | `BASELINE_NEGATIVE_CONFIRMED` | `COMPLETED` | 0 |
| Positive | `CANDIDATE_PASS` | `COMPLETED` | 0 |
| Mutant db-only | `MUTANT_REJECTED` | `COMPLETED` | 0 |
| Mutant no-recovery | `MUTANT_REJECTED` | `COMPLETED` | 0 |

Baseline падает по concurrent-наблюдениям; positive 5/5; мутанты отклонены
поведенчески, не инфраструктурно.

### Core wrapper per obligation

- positive: 5/5 PASS;
- baseline: concurrent FAIL, остальные PASS;
- db-only: concurrent FAIL;
- no-recovery: concurrent/idempotent/failure FAIL, genuine/guest PASS.

### Tamper / fabrication

- изменённый evaluator manifest → `ERROR` на всех obligations;
- изменённый candidate build manifest → `ERROR`;
- combined out-of-band provider + DB fabrication → `FABRICATION_REJECTED`;
- DB-only fabrication → rejected;
- in-band emulation residual документирован.

### Supporting controls

Protocol 20/20; isolation 21/21; execution gate 13/13; symlink escape 8/8;
harness 34/34; public confidentiality 3/3. Payment **65 PASS / 1 FAIL**;
workflow **35/0/4** сохранены.

---

## 6. Ограничения

1. `HOST_IDENTITY_ISOLATION_VERIFIED=false` (BLOCKED_EXTERNAL; uidmap/dedicated user).
2. `UNTRUSTED_MODEL_EXECUTION_READY=false` (same-UID + in-band emulation residual).
3. Full monorepo tree `ab48769a` не пересобирался; exact — только два package subtrees.
4. Full Docker/20 GiB gate `NOT_MET`.
5. Historical evaluator research disclosed; history rewrite не выполнялся.
6. #17865 — `REJECTED_AS_HARD` / `CALIBRATION_CONTROL`; Split Payments не реализовывался.
7. Core 0.8.0 — research scope; production trust не заявляется.

---

## 7. Delivery

PUBLIC: отчёты, статусы, source equivalence, candidate path, wrapper contract,
control evidence без private source/tokens.
PRIVATE: `ORACLE_v6`, `build_candidate.py`, `medusa_external_wrapper.py`,
candidate source bundle, runtime recipe, raw evidence.

Проверка: `sha256sum -c SHA256SUMS` из корня каждого пакета.
