# Auditor handoff — Medusa lab v7 (02.12.2026)

**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая reviewed-ревизия:** `6d076f7c3c968b074577550e382a831b9482768d` (v6.1)
**Новая ревизия:** tag `pr3-final-v7-20261202` (точный commit — цель тега; см. `PROVENANCE.json`).
**Core baseline:** `Davidmasle/sdvg` `b12ba8e1…` / `sdvg-core-v0.8.0`.
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.

## Ответ на findings v6.1

- **F1 build host read/write:** build перенесён в bwrap; source audit до компиляции;
  controller tsconfig; safe_export dist; trusted package.json. `build-escape` 5/5.
- **F2 evaluator source in mount:** `/app` содержит только app host/config/provider/
  jest/preload/node_modules; supervisor/observer/wrapper не монтируются.
  Real-mount control 9/9; probe проверяет `/app/...`.

## Что проверить независимо

1. `sha256sum -c SHA256SUMS` в пакетах и `evidence/v7`.
2. Exact source: `941/941` blob SHA; subtrees `2db3618a…` / `10ebed8f…`; upstream
   tree `ab48769a…`.
3. Пересобрать baseline/positive/мутантов через `build_candidate.py` (bwrap) и
   запустить `run_independent_v5.py --candidate-package`.
4. `run_build_escape_controls.py` → 5/5; `run_v5_mount_control.py` → 9/9.
5. Core wrapper: positive 5/5 PASS; baseline concurrent FAIL; tamper → ERROR.
6. Combined forgery → `FABRICATION_REJECTED`; protocol 20/20; isolation 21/21;
   execution 13/13; symlink 8/8; harness 34/34.
7. Host identity: `newuidmap`/`newgidmap` absent, sudo with password;
   `HOST_IDENTITY_ISOLATION_VERIFIED=false / BLOCKED_EXTERNAL`.

## Локальные пути

- runtime `/tmp/opencode/medusa-npm`
- evaluator `/tmp/opencode/medusa-npm/oracle-v5`
- scoped source `/tmp/opencode/medusa-candidate`
- v7 builds `/tmp/opencode/v7-build/{base,positive,mutant-db-only,mutant-no-recovery}`
- v7 runs `/tmp/opencode/v7-runs/*`
- wrapper plans `/tmp/opencode/wrapper-run/v7-*.plan.json`
- controls `/tmp/opencode/v7/evidence/*`

## Ограничения

- full monorepo tree `ab48769a` не пересобирался; exact — два package subtrees;
- published `@medusajs/*@2.23.0` dependency closure;
- host identity BLOCKED_EXTERNAL;
- in-band emulation residual; `UNTRUSTED_MODEL_EXECUTION_READY=false`;
- Payment 65/66 сохранён; #17865 не переоткрывался; Split Payments не реализовывался.
