# Auditor handoff — Medusa readiness v4 (01.12.2026)

**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущий reviewed head (v3):** `33c7427d656bb8651324ee6d84b6f708ee770346`
**Новая ревизия:** tag `pr3-final-v4-20261201` (точный commit — цель аннотированного тега; см. `PROVENANCE.json` и GitHub).
**База:** `main` (`8a7861d6a68bb225adbfd208b15c7f93ddc9b48f`).
**Draft:** yes; `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

**Medusa pin:** `9ae9e32ca558d3a7985f2ec8f655ac182276a450` / tree
`ab48769a7bf6ada3e29d21a51abf6b535d61e10e`, 2.23.0.
**Исторический pin:** `542caefc231959d2f98fefcea4291521b9aef94a` / tree
`070638fa47bd80671ab2f50d575387a021edd38f`, 2.22.7.

## Что изменено в v4

1. **B1:** `supervisor/execution_gate.py`; fail-closed verdict требует `child_rc==0`,
   `jest.success=true`, точные 5 assertion identities/counts, отсутствие
   timeout/OOM/sandbox. Infrastructure failures → `NOT_VERIFIED`, не
   `CANDIDATE_FAIL`. WebAssembly teardown OOM смягчён (`--expose-gc`,
   `NODE_OPTIONS`, `MemoryMax=12G`), но clean positive rerun **NOT_RUN**.
2. **B2:** удалён host-side `shutil.copytree`; in-place sandbox build tree;
   `supervisor/safe_export.py` с `lstat`/`O_NOFOLLOW`, отказом от symlinks,
   special files и traversal; runtime symlink audit. Исходная auditor-проба
   воспроизведена и отклонена.
3. **B3:** admin/provider capabilities разделены; admin capability не в child
   env; supervisor arms и выполняет `mark_stale`/`fail_next` внешне; app DB
   least-privilege (owner-only ephemeral DB) + отдельная SELECT-only роль для
   supervisor. Combined control показывает **RESIDUAL_FORGERY_POSSIBLE**:
   provider capability + app-DB writes всё ещё достаточны. Полное закрытие
   требует process/UID-separated module host.

## Что проверить независимо

1. `sha256sum -c SHA256SUMS` в PUBLIC, PRIVATE и вложенных evidence-каталогах.
2. `python3 ORACLE_v4/supervisor/run_execution_controls.py` → 13/13.
3. `python3 ORACLE_v4/supervisor/run_protocol_controls.py` → 20/20
   (включая `PROVIDER_CANNOT_ARM`, `ADMIN_CANNOT_CREATE`).
4. `python3 ORACLE_v4/supervisor/run_isolation_controls.py` → 21/21.
5. `python3 ORACLE_v4/supervisor/run_symlink_escape_control.py` → 8/8.
6. `python3 ORACLE_v4/supervisor/run_combined_forgery_control.py` → ожидаемо
   `RESIDUAL_FORGERY_POSSIBLE`; это осознанный результат, не PASS.
7. `python3 -m unittest discover -s tests -p 'test_*.py'` → 34/34.
8. v4 positive/baseline/mutant rerun на реальном Medusa — **NOT_RUN** в этой
   сессии; требуется pinned checkout, node_modules и PG Unix socket.
9. Проверить `FINAL_READINESS_MATRIX.json`: `TRUSTED_REVISION_CALIBRATION_READY`
   и `UNTRUSTED_MODEL_EXECUTION_READY` — раздельные статусы.
10. Подтвердить `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.

## Ограничения, которые нельзя обходить формулировками

- Same host UID: user namespace `uid 65534` — **не** separate host identity.
  Для отдельной identity нужен root/CAP_SETUID или setuid
  `newuidmap`/`newgidmap` + subuid/subgid, либо dedicated host user/VM.
- B3 residual: provider capability и app DB находятся в том же процессе, что
  candidate-код. `UNTRUSTED_MODEL_EXECUTION_READY=false`.
- Full Docker/monorepo 20 GiB не подтверждён. Focused native controls — PASS.
- Historical independent audit относится к `542caefc`; это не приёмка v4.
- Payment 65/66 — upstream test/source contradiction; 66/66 не заявляется.
- #17865 hard qualification закрыта как `REJECTED_AS_HARD`; не переоткрывать.
- Split Payments не реализовывался; coding models и main A/B не запускались.

## Точные identities (v4)

См. `BLOCKING_FINDINGS_CLOSURE.json`, `FINAL_ORACLE_EXECUTION_RESULTS.json` и
`PROVENANCE.json` пакета. Хэши evaluator/control манифестов указаны там же.
