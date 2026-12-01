# Auditor handoff — Medusa readiness v5 (02.12.2026)

**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая v4-ревизия:** `33dc036f9529edab960f4a976db92514e98c19f0`
**Новая ревизия:** tag `pr3-final-v5-20261201` (точный commit — цель аннотированного тега; см. `PROVENANCE.json`).
**База:** `main` (`8a7861d6a68bb225adbfd208b15c7f93ddc9b48f`).
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

**Medusa pin:** `9ae9e32ca558d3a7985f2ec8f655ac182276a450` / tree
`ab48769a7bf6ada3e29d21a51abf6b535d61e10e`, version 2.23.0.
**Runtime v5:** published `@medusajs/*@2.23.0` release reconstruction (exact monorepo tree not rebuilt).

## Что изменено в v5

1. **Process separation:** candidate Medusa app в отдельном bwrap-процессе; supervisor и
   observer — вне него. Candidate не получает observer socket, admin/provider
   capability и evaluator DB credentials.
2. **Command-scoped provider relay:** каждая provider-операция требует
   `command_id`, выданный supervisor’ом; out-of-band/wrong-scenario/wrong-command/
   admin ops отклоняются.
3. **Least-privilege DB:** app role — owner только эфемерной БД; evaluator —
   отдельная SELECT-only роль; observer store — отдельный SQLite.
4. **OOM fixed:** WebAssembly teardown OOM root-caused to `prlimit --as=16GiB`,
   not the 12 GiB cgroup; 16 GiB reproduces, 32 GiB clean; peak cgroup 356.6 MiB.
5. **Real controls:** baseline negative, positive, both mutants executed with
   `child_rc=0` and `execution_status=COMPLETED`.

## Что проверить независимо

1. `sha256sum -c SHA256SUMS` в PUBLIC, PRIVATE и вложенных evidence-каталогах.
2. `run_protocol_controls.py` → 20/20.
3. `run_isolation_controls.py` → 21/21.
4. `run_execution_controls.py` → 13/13.
5. `run_symlink_escape_control.py` → 8/8.
6. `run_combined_forgery_v5.py` → `FABRICATION_REJECTED` (out-of-band/DB-only);
   in-band residual documented.
7. Real runs (see `FINAL_ORACLE_EXECUTION_RESULTS.json`):
   baseline `BASELINE_NEGATIVE_CONFIRMED`; positive `CANDIDATE_PASS`;
   mutants `MUTANT_REJECTED`; all `child_rc=0`, `COMPLETED`.
8. `python3 -m unittest discover -s tests -p 'test_*.py'` → 34/34.
9. `FINAL_READINESS_MATRIX.json`: separate statuses:
   `PROCESS_SEPARATION_IMPLEMENTED=true`,
   `HOST_IDENTITY_ISOLATION_VERIFIED=false`,
   `COMBINED_FORGERY_REJECTED=true`,
   `REAL_*` true on the 2.23.0 release reconstruction,
   `UNTRUSTED_MODEL_EXECUTION_READY=false`.
10. Подтвердить `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.

## Ограничения, которые нельзя обходить формулировками

- **Host identity:** same host UID 1000; user namespace uid 65534 — не separate
  host identity. Нужен `uidmap`/setuid `newuidmap`/`newgidmap` или dedicated
  user/VM. Точные команды — в `ISOLATION_EVIDENCE.json`.
- **In-band emulation:** candidate, выполняющий команды supervisor’а, может
  эмулировать ожидаемое поведение для этих команд. Это не out-of-band forgery;
  для различения нужен более глубокий module sandbox.
  `UNTRUSTED_MODEL_EXECUTION_READY=false`.
- **Runtime identity:** published 2.23.0 release, не exact monorepo tree
  `ab48769a`; exact-tree v3 evidence сохранён, exact-tree rebuild `NOT_RUN`.
- Full Docker/20 GiB gate `NOT_MET`.
- Historical evaluator research disclosed; history rewrite не выполнялся.
- Payment 65/66 — upstream test/source contradiction; 66/66 не заявляется.
- #17865 — `REJECTED_AS_HARD` / `CALIBRATION_CONTROL`; Split Payments не
  реализовывался; coding models и A/B не запускались.

## Точные identities

См. `FINAL_ORACLE_EXECUTION_RESULTS.json`, `PROVENANCE.json` и
`BLOCKING_FINDINGS_CLOSURE.json`.
