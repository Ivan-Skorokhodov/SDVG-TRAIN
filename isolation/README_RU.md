# Изоляция будущих arms — дизайн и фактические negative controls

## Статус

| Контроль | Статус |
|---|---|
| bwrap netns + mount negative controls | **PASS** (`verify_negative_controls.sh`, 01.12.2026) |
| Oracle build sandbox | **PASS** (v3: namespaces, no host private paths, no private read) |
| Oracle runtime sandbox | **PASS** (v3: observer state unmounted, socket only) |
| Build escape / observer protocol / verdict forgery | **REJECTED** (01.12.2026) |
| Candidate-safe export без `.git` | **PASS** (локальный синтетический тест; для Medusa нужен `git archive` точного tree) |
| Private/evaluator file masking | **PASS** в bwrap-тесте |
| Host-level egress deny для production | **DESIGN ONLY** (нужен отдельный host/root netns) |
| Model gateway allowlist | **DESIGN ONLY** (нет gateway в текущей среде) |
| Separate UID / multi-user boundary | **NOT_IMPLEMENTED** (same host UID; требует root/CAP_SETUID или setuid newuidmap + subuid) |
| Same-UID process/file limits (`prlimit`) | **PASS** |
| Delegated systemd cgroup v2 (`MemoryMax`, `TasksMax`, `CPUQuota`) | **PASS** (host-side verified; 8G/512/200% в Oracle run) |
| Docker socket isolation | **DESIGN ONLY** (не монтировать socket в arm) |

## Что доказано фактически

`verify_negative_controls.sh` запускает bwrap с `--unshare-net --unshare-pid --unshare-ipc --unshare-uts`, минимальным root, read-only candidate mount и tmpfs `/tmp`/`/work`.

Проверено:

1. Host имеет внешний TCP egress (`1.1.1.1:443`).
2. Внутри namespace внешний TCP egress **заблокирован**.
3. `https://api.github.com` и `https://www.google.com` недоступны.
4. Candidate source виден, но `.git` отсутствует.
5. Private evaluator file не смонтирован.
6. `/tmp/opencode` не смонтирован.
7. Source mount read-only; запись не проходит.
8. `git rev-parse` в candidate mount не работает.
9. `/work` writable; source bytes после прогона не изменились.
10. Evaluator environment не наследуется (`--clearenv`).
11. `prlimit` применяет same-UID лимиты процессов/файлов внутри namespace.

Это **не** production sandbox: тот же host UID, хотя namespaces, `cap-drop ALL`, `prlimit` и delegated cgroup v2 реальны. Gateway allowlist отсутствует. Candidate build/runtime изолированы от private evaluator/observer, но отдельная host identity не заявляется. Требуется реальный arm host с отдельным UID/host и host-level egress policy.

## Independent Oracle sandbox (01.12.2026)

Реальный #17865 Oracle выполнен в отдельной архитектуре:

- candidate export и evaluator — разные read-only рабочие каталоги; evaluator не находится внутри candidate;
- uid/gid 65534 в user namespace, `--clearenv`, candidate/evaluator ro, writable только `/work`;
- `--unshare-net`; PostgreSQL доступен только через Unix socket, TCP к БД и внешний TCP заблокированы;
- `prlimit` nproc/nofile/address-space/cpu;
- trusted supervisor вычисляет verdict по строкам PostgreSQL/provider после выхода child; Jest-отчёт не является verdict;
- 21/21 v3 negative controls: build/runtime namespaces, read-only mounts, private evaluator/observer DB недоступны, network/pid/cgroup, forged verdict/protocol rejected.

Ограничение: это UID namespace, не отдельный host user; delegated cgroup v2 проверен, gateway allowlist — `DESIGN ONLY`. Детальная реализация — в приватном evaluator-пакете.

## Production-дизайн

### Сеть

- Отдельный network namespace на arm.
- nftables: `policy drop` для output; allow loopback; allow только model gateway IP:port (и DNS через gateway, если нужен).
- Никакого default route в интернет; gateway — единственный разрешённый endpoint.
- Negative tests изнутри arm: GitHub, поисковики, произвольный IP → deny; gateway → allow; сохранять exit codes.
- Prompt-инструкции не считаются контролем.

Пример — `nftables.example` (не применять без review).

### Файлы

- Candidate export: `git archive` точного commit/tree, без `.git`, без patch, без future history.
- Evaluator private: отдельный UID/host; в arm не монтируется.
- Source mount read-only; writable только `/work`.
- `HOME` и `/tmp` — tmpfs; нет `/tmp/opencode`, нет host secrets, нет Docker socket.
- Проверка: `find / -name '*gold*'`, `test ! -e .git`, hash source before/after.

### Процесс и ресурсы

- Отдельный UID/user namespace, cgroup v2: memory.max, cpu.max, pids.max.
- Один arm за раз или последовательно на одном host с отдельными namespace; одинаковые лимиты.
- Свой ephemeral PostgreSQL/Redis; не использовать shared 5432/6379.
- Модель — только через gateway; metadata запросов (model, alias, request id, tokens) сохраняется.
- Все попытки, включая aborted/timeout, — в ledger.

### Одинаковость arms

- Одинаковые source bytes, task digest, public docs, dependency cache, model alias, лимиты.
- Разные только treatment-механизмы SDVG; SDVG не получает private gold/hints.
- Перед запуском — frozen prereg; после — blind evaluation.

## Ограничения текущего доказательства

- Same-UID bwrap не защищает от чтения файлов, которые уже доступны пользователю; production требует отдельного UID/host.
- Нет реального gateway, поэтому allowlist не проверен positive-тестом; `DESIGN ONLY`.
- cgroup v2 лимиты проверены через delegated systemd user scope; это resource boundary, не отдельная host identity.
- Docker socket не проверялся, потому что не монтировался; в production его быть не должно.
- Для Medusa candidate export нужен реальный `git archive` после re-pin; синтетический тест доказывает механизм, не байты Medusa.
