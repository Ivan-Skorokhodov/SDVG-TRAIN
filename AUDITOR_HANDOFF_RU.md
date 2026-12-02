# Auditor handoff — Medusa lab v8 (02.12.2026)

**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая reviewed-ревизия:** `f7cd2f9f2150d163e645abfd0cb21a45a48abc89` (v7)
**Новая ревизия:** tag `pr3-final-v8-20261202` (точный commit — цель тега; см. `PROVENANCE.json`).
**Core baseline:** `Davidmasle/sdvg` `b12ba8e1…` / `sdvg-core-v0.8.0`.
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.

## Ответ на F3 и residuals

- **F3:** per-run PostgreSQL container, `--network none`, `scram-sha-256`,
  app-role-only; postgres/eval passwords только у supervisor; PUBLIC CONNECT
  на `postgres`/`template1` отозван; `COPY TO PROGRAM` запрещён.
  `run_db_isolation_control.py` из точного app mount — **8/8 PASS**.
- **R1:** direct `--candidate-package` через `safe_export`; control 1/1.
- **R2:** `core.fsmonitor=false`; build control 6/6.
- **R3:** runtime package.json из baseline `git show`.
- **R4:** type-only tsc errors документированы.
- **R5:** `evidence/v8/SHA256SUMS` добавлен.
- **R6:** probe/real-mount control 9/9.

## Что проверить независимо

1. `sha256sum -c SHA256SUMS` в пакетах и `evidence/v8`.
2. Exact source: `941/941` blob SHA; subtrees `2db3618a…` / `10ebed8f…`.
3. Пересобрать baseline/positive/мутантов через `build_candidate.py` (bwrap) и
   запустить `run_independent_v5.py --candidate-package` (per-run PG).
4. `run_db_isolation_control.py` → 8/8; `run_build_escape_controls.py` → 6/6;
   `run_direct_package_control.py` → 1/1; `run_v5_mount_control.py` → 9/9.
5. Core wrapper: positive 5/5 PASS; baseline concurrent FAIL; tamper → ERROR.
6. Combined forgery → `FABRICATION_REJECTED`; protocol 20/20; isolation 21/21;
   execution 13/13; symlink 8/8; harness 34/34.
7. Host identity: `newuidmap`/`newgidmap` absent, sudo with password;
   `HOST_IDENTITY_ISOLATION_VERIFIED=false / BLOCKED_EXTERNAL`.

## Локальные пути

- runtime `/tmp/opencode/medusa-npm`
- evaluator `/tmp/opencode/medusa-npm/oracle-v5`
- source `/tmp/opencode/medusa-candidate`
- builds `/tmp/opencode/v7-build/*` (exact-source; v8 uses same dists)
- v8 runs `/tmp/opencode/v8-runs/*`
- v8 evidence `/tmp/opencode/v8/evidence/*`
- wrapper plans `/tmp/opencode/wrapper-run/v8-*.plan.json`

## Ограничения

host identity BLOCKED_EXTERNAL; in-band emulation residual; full monorepo tree
не пересобирался; Payment 65/66 сохранён; #17865 не переоткрывался; Split
Payments не реализовывался.
