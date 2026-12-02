# Evidence index — 01.12.2026

| Путь | Что доказывает |
|---|---|
| `repin-identity-check.log` | `prepare-sdvg-refs` воспроизводит исторический и текущий `refs.json` (`IDENTITY_MATCH`); патчи `542caefc` и `9ae9e32` совпадают. |
| `harness-tests-20261201.log` | HISTORICAL: 30/30 (27 исходных + 3 confidentiality). Каноническое текущее значение — 34/34 в `harness-tests-v3-20261201.log`. |
| `isolation-negative-controls-20261201.log` | bwrap negative controls: net blocked, private masked, source ro, no `.git`. |
| `resource-profile-*/profile.json` | Read-only ресурсный профиль прошлого замера; фактический профиль — в `runtime-verification-20261201.json`. |
| `check-repin.log` | Статическая согласованность source.env, SOURCE_PINS, qualification, control, refs и отсутствие приватных маркеров; PASS. |
| `source-fetch-attempt-20261201.log` | Историческая попытка `source fetch`; DNS fail, checkout не создан; pin не затронут. |
| `pin-verification-20261201.json` | Точные Medusa и SDVG commit/tree, версии и лицензионные границы. |
| `baseline-execution-20261201.json` | Исторический focused-прогон; актуальные метрики — в `runtime-verification-20261201.json`. |
| `runtime-verification-20261201.json` | Node 22.22, Payment/Workflow, peak RSS, storage и ограничения. |
| `currency-controls-20261201.json` + `currency-controls/` | Все пять точных refs, masked base-test и логи. |
| `oracle-execution-20261201.json` | Публичная сводка реального #17865 Oracle без приватного patch. |
| `independent-oracle-20261201.json` | Independent UID/net/mount sandbox, trusted supervisor, baseline/positive/mutant verdicts. |
| `dependency-closure-20261201.json` | Runtime closure без Enterprise-only каталогов. |
| `provenance-20261201.json` | Source/historical/SDVG pins и evaluator manifest. |
| `independent-negative-controls-20261201.log` | 10 проверок sandbox boundary. |
| `sdvg-verification-20261201.json` | Исполненные SDVG проверки и карта доступных/недоступных возможностей. |
| `resource-profile-*/SHA256SUMS` | Хеши профиля. |

Проверка:

```bash
cd evidence
sha256sum -c SHA256SUMS
```

## Oracle v2 hardening (01.12.2026)

| Путь | Что доказывает |
|---|---|
| `independent-oracle-v2-20261201.json` | Independent supervisor: sandboxed candidate build/runtime, observer outside candidate, baseline/positive/mutants. |
| `independent-negative-controls-v2-20261201.log` | 14 runtime sandbox checks: observer state unmounted, socket only, read-only mounts, network/DB isolation. |
| `build-negative-controls-v2-20261201.log` | 7 build sandbox checks: no host private paths, no private evaluator read, only `/work` writable. |
| `tamper-negative-controls-v2-20261201.json` | Build escape rejected; fake app-DB verdict rows ignored; observer state unreadable. |
| `provenance-v2-20261201.json` | Source pins, historical pins, SDVG pins and pinned Git diff config. |
| `git-diff-config-20261201.log` | `core.abbrev=8` diff config reproduces recorded patch SHA; `PATCH_MANIFEST_MATCH`. |

Standalone `verify_jest_report.py` is `DIAGNOSTIC_ONLY`; it is not a verdict or
trust boundary. The trusted verdict is the observer SQLite computed by the
supervisor.

## Oracle v3 hardening (01.12.2026)

| Путь | Что доказывает |
|---|---|
| `observer-protocol-security-v3-20261201.json` | Protocol v3: нет `record`; предрегистрация, token, replay/lifecycle guard; 15/15 adversarial controls. |
| `isolation-negative-controls-v3-20261201.json` | 21/21 build/runtime controls: namespaces, read-only mounts, network/pid/cgroup, private evaluator недоступен. |
| `oracle-v3-runs-summary-20261201.json` | Точные candidate/evaluator identities и verdicts: baseline, positive, two mutants, protocol forgery, verdict forgery, build escape. |
| `resource-measurements-v3-20261201.json` | Current vs historical resource measurements; H07 = focused PASS, full 20 GiB NOT_MET. |
| `final-readiness-matrix-v3-20261201.json` | Финальная матрица готовности v3. |
| `harness-tests-v3-20261201.log` | Канонический harness: 34/34 PASS. |

`record` больше не существует как операция observer'а; verdict считается
супервизором по event log + отдельному чтению application DB. Child Jest и
candidate-supplied payload не являются verdict source.
