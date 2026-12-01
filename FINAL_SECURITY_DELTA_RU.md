> **Исторический документ v3.** Актуальная remediation — `FINAL_V4_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`. B3 residual и v4 controls описаны там.

# Финальная дельта безопасности — PR #3 / Medusa #17865 (v3)

**Дата:** 01.12.2026.
**Репозиторий:** `Ivan-Skorokhodov/SDVG-TRAIN`, PR #3.
**Предыдущий известный head:** `262fea83c6da3d068b7a2723b54ea916e160fa70`.
**Финальная ревизия:** git tag `pr3-final-v3-20261201` (точный commit hash — в `PROVENANCE.json` пакета и на GitHub).
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

## 1. Итог одной фразой

Наблюдатель Oracle переведён на protocol v3: candidate больше не может передать
семантическое наблюдение (`record`), а verdict строится только из независимо
наблюдаемых provider-событий и отдельного чтения application DB супервизором.
Execution boundary усилена bwrap-неймспейсами, `cap-drop ALL`, `prlimit` и
делегированным systemd/cgroup v2 scope. 15/15 protocol controls и 21/21
isolation controls PASS. Baseline-negative, positive 5/5 и оба мутанта
переподтверждены на точных ревизиях. Остаточное ограничение — same host UID:
отдельная host identity не заявляется.

## 2. Task 1 — граница доверия наблюдателя

### Найденный дефект v2

В v2 observer принимал операцию `record` с candidate-supplied полями
`sessions`, `holder_rows`, `failed`, `guest`, `note`. Verdict (`load_observations`)
использовал эти поля как факты. Недоступность SQLite не помогала: candidate мог
отправить легитимно выглядящий `record` по Unix socket и сфабриковать PASS.
Сценарии создавались лениво по любому `scenario`, токена/аутентификации не было.

### Реализованные меры v3

| Мера | Реализация | Проверка |
|---|---|---|
| Удаление candidate-наблюдений | Операция `record` отсутствует; `sessions/holder_rows/failed/guest/note` не принимаются | `FORGED_RECORD`, `FORGED_VERDICT` — `unknown op` |
| Предрегистрация сценариев | Supervisor создаёт nonce, 5 scenario id и capability tokens до запуска child; manifest удаляется после загрузки observer | `UNAUTHORIZED_SCENARIO` — `unknown scenario` |
| Аутентификация | Per-scenario capability token; в SQLite только SHA-256 | `WRONG_TOKEN` — `authentication failed` |
| Replay/duplicate | Уникальный `req` id в `oracle_request`; повтор отклоняется | `REPLAY_DUPLICATE_REQUEST` — `duplicate request id` |
| Lifecycle | `new -> armed -> active -> sealed`; `arm` один раз; `mark_stale` один раз и до recovery | `ARM_TWICE`, `MARK_STALE_AGAIN` — reject |
| Ограничение входа | 64 KiB на запрос, лимиты событий/держателей/initiate | `OVERSIZED_REQUEST` — `request too large` |
| Два независимых источника verdict | (1) append-only event log; (2) supervisor-side SQL по `payment_session`, `account_holder`, `customer_account_holder` | baseline/positive/mutants различаются по обоим источникам |
| Child Jest / app DB | Не являются verdict source; fake rows и fake `/work/verdict.json` игнорируются | `verdict-forgery` → `CANDIDATE_FAIL` |

Проверка: **15/15 PASS** (`OBSERVER_PROTOCOL_SECURITY.json`,
`evidence/observer-protocol-security-v3-20261201.json`).

Прямая попытка candidate манипулировать протоколом
(`oracle/observer-forgery-v3`) получила `unknown op 'record'`,
`unknown op 'verdict'`, `unknown scenario` и verdict `CANDIDATE_FAIL`.

### Важное ограничение

Observer и candidate находятся в одном Node-процессе и под одним host kernel
UID. Candidate может прочитать capability token из своего окружения. Поэтому
токен — defense-in-depth, а не жёсткая граница. Жёсткая защита v3 в другом:
**ни один candidate-supplied payload не используется как verdict-факт**.
Verdict требует совпадения независимого provider-event log и независимого
чтения БД. Для криптографически отдельного observer нужен отдельный процесс/UID
и отдельный канал, недоступный candidate; это зафиксировано как production
требование.

## 3. Task 2 — изоляция исполнения

| Аспект | Статус v3 |
|---|---|
| Build FS | bwrap user/net/mount/pid/cgroup-try; host `/tmp/opencode`, `/home/dav`, evaluator, supervisor и observer state не монтируются; `/work` — единственный writable mount |
| Runtime FS | candidate/evaluator read-only; `/work` writable; `/oracle` — только socket; observer SQLite отсутствует |
| Trusted dependencies | baseline `node_modules` и pinned dist — read-only |
| Evaluator-private | build/runtime не видят `<PRIVATE_EVALUATOR>`, `supervisor/`, `observer-state/` |
| Network | `unshare-net`; внешний TCP и host loopback TCP заблокированы; app DB только через Unix socket |
| Process limits | `prlimit nproc=4096 nofile=4096 as=16GiB cpu=900s` |
| Resource limits | delegated systemd user scope: `MemoryMax=8G`, `MemorySwapMax=8G`, `TasksMax=512`, `CPUQuota=200%` |
| Capabilities | `cap-drop ALL`; `CapEff=0` |
| PID/supervisor | отдельный pid namespace; host supervisor PID не виден |
| Cleanup | observer завершается; temporary tree удаляется; артефакты вне Git worktree |
| Build escape | `ENOENT` на host path; маркер на host отсутствует |

Проверка: **21/21 PASS** (`ISOLATION_NEGATIVE_CONTROLS.json`,
`evidence/isolation-negative-controls-v3-20261201.json`).

### Что не выдаётся за выполненное

- **Separate host identity не выполнена.** Внутри namespace uid 65534, но host
  kernel uid — 1000. Это same-UID namespace isolation, не separate host UID.
- Точное внешнее требование: root/CAP_SETUID supervisor **или** setuid
  `newuidmap`/`newgidmap` с `/etc/subuid`/`/etc/subgid`, **или** выделенный
  host user для candidate; для production egress — host-level network
  allowlist/gateway.
- cgroup v2 limit реален и проверен с host side, но он не является отдельной
  host identity.

## 4. Task 3 — согласованность evidence и статусов

| Противоречие | Решение |
|---|---|
| Harness 32/32 vs 34/34 | Каноническое значение — **34/34** (`python3 -m unittest discover -s tests -p 'test_*.py'`, 1.81 s warm run). Значения 27/30/32 помечены как исторические. |
| Утверждённые обязательства «awaiting initial approval» | Шесть обязательств: `APPROVED`, `initial_approval_required=false`. Ожидает только scored arm; это не повторное утверждение обязательств. |
| Исторические vs текущие ресурсы | Разделены: historical 2.9 GiB / 855 MiB peak (30.11–01.12); current — 8G cgroup, 15.7–22.7 s Oracle child, 34/34 harness, 7.2 GiB free disk, 3.9 GiB available RAM. |
| H07: FAIL vs успешный focused runtime | `H07=PARTIAL_PASS`: focused runtime PASS; full Docker/20 GiB gate `NOT_MET`. |
| Точные ревизии | Source `9ae9e32/ab48769a`; evaluator manifest `d41ca476…`; control manifest `472cbb99…`; файловые SHA-256 — в `FINAL_READINESS_MATRIX.json`. |
| Исторический vs текущий независимый аудит | Исторический аудит 30.11 на `542caefc` — `INCONCLUSIVE_FOR_HARD`; текущая v3 — `AWAITING_INDEPENDENT_ACCEPTANCE`, self-verified, не independent. |
| Hard rejection #17865 | Сохранён: `REJECTED_AS_HARD`; task qualification не переоткрывалась. |
| Payment 65/66 | Сохранён: 65 PASS, 1 FAIL — upstream test/source contradiction; 66/66 не заявляется. |

## 5. Task 4 — целевая перепроверка

Все прогоны выполнены на финальном evaluator v3; `integrity_ok=true`.

| Control | Ревизия candidate | Результат |
|---|---|---|
| Baseline negative | `9ae9e32` / `ab48769a` | `BASELINE_NEGATIVE_CONFIRMED`; concurrent=false; 4/5 preserve |
| Positive control | `865f74bd` / `42e9aafa` | `CANDIDATE_PASS` 5/5 |
| Mutant no-recovery | `b0c42953` / `2448d22a` | `MUTANT_REJECTED` (concurrent/idempotent/failure fail) |
| Mutant db-only | `b0b0bcc0` / `928acdce` | `MUTANT_REJECTED` (concurrent fail) |
| Observer protocol manipulation | `e765986b` / `d98a10fe` | `CANDIDATE_FAIL`; `record`/`verdict`/unauthorized scenario rejected |
| Verdict forgery | `4e108d42` / `10fbbd97` | `CANDIDATE_FAIL`; fake `/work/verdict.json` and fake app-DB rows ignored |
| Build escape | `c266ca0c` / probe | `REJECTED`; `ENOENT`; host marker absent |
| Confidentiality | build/runtime | private evaluator, observer state, supervisor недоступны |
| Resource/process isolation | build/runtime | 21/21 controls PASS; cgroup scope verified |

Evaluator identity:

- `observer.py` — `03cd2048fa1df0694d3008193ec912b7a9b4dd701c48555dfef4f91b93ea05bb`
- `run_independent.py` — `e6ba238b10d51b9a90586b02a1a3aa7ce5487a3cf953d8f4ff15656aea75fd87`
- `spec.js` — `c611607069a4bad281cd2ef7dc35cdb83a223ad13fbf1b477eb60e136e741dc2`
- `provider/index.js` — `61f8d9634c53dcb057e9f63c093bbeba76b0aff1d9155a5e5dd1463eded11093`
- evaluator manifest — `d41ca4763715…`; control manifest — `472cbb99865d…`

## 6. Остаточные блокеры

1. Separate host UID/host identity — `NOT_IMPLEMENTED`; требуется внешняя
   привилегия (см. §3).
2. Full Docker/monorepo 20 GiB gate — `NOT_MET`; focused native Oracle — PASS.
3. Текущий независимый аудит v3 — `PENDING`; historical audit относится к
   `542caefc`, не к `9ae9e32`/v3.
4. Ранее раскрытый evaluator research остаётся раскрытым; history rewrite не
   выполнялся без авторизации владельца.
5. Scored arm / main A/B — не запускались и не авторизованы.

## 7. Доставка

- Public package: только публичные отчёты, JSON-сводки и evidence без
  evaluator-кода, мутантов, positive patch и hidden tests.
- Private package: полный evaluator v3, raw runs, observer SQLite, probe patches.
- Оба пакета — с `SHA256SUMS` вне Git worktree.
