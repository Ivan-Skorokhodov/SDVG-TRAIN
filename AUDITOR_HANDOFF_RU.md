# Auditor handoff — Medusa lab v9 (02.12.2026)

**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая reviewed-ревизия:** `f064267d6667d6034977bc1a015715319f77404f` (v8)
**Новая ревизия:** tag `pr3-final-v9-20261202` (точный commit — цель тега; см. `PROVENANCE.json`).
**Core baseline:** `Davidmasle/sdvg` `b12ba8e1…` / `sdvg-core-v0.8.0`.
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.

## Что изменилось после v8

- **R7:** shipped `run_build_escape_controls.py` теперь schema /8 с
  `FSMONITOR_DISABLED`; evidence перегенерирован из shipped evaluator, **6/6**.
- **R1b:** root-symlink аудит до `resolve()`; direct package **2/2**.
- **R6b:** probe проверяет candidate-visible observer/state пути; structural
  absence — real-mount control **9/9**.

## Что проверить независимо

1. `sha256sum -c SHA256SUMS` в пакетах и `evidence/v9`.
2. Exact source: `941/941` blob SHA; subtrees `2db3618a…` / `10ebed8f…`.
3. Пересобрать baseline/positive/мутантов через `build_candidate.py` (bwrap) и
   запустить `run_independent_v5.py --candidate-package` (per-run PG).
4. `run_db_isolation_control.py` → 8/8; shipped `run_build_escape_controls.py`
   → 6/6 (schema /8, `FSMONITOR_DISABLED`); `run_direct_package_control.py` → 2/2;
   `run_v5_mount_control.py` → 9/9.
5. Core wrapper: positive 5/5 PASS; baseline concurrent FAIL; tamper → ERROR.
6. Combined forgery → `FABRICATION_REJECTED`; protocol 20/20; isolation 21/21;
   execution 13/13; symlink 8/8; harness 34/34.
7. Host identity: `newuidmap`/`newgidmap` absent, sudo with password;
   `HOST_IDENTITY_ISOLATION_VERIFIED=false / BLOCKED_EXTERNAL`.

## Локальные пути

- runtime/evaluator `/tmp/opencode/medusa-npm`, `/tmp/opencode/medusa-npm/oracle-v5`
- source `/tmp/opencode/medusa-candidate`
- builds `/tmp/opencode/v7-build/*` (exact-source dists)
- v9 runs `/tmp/opencode/v9-runs/*`
- v9 evidence `/tmp/opencode/v9/evidence/*`
- wrapper plans `/tmp/opencode/wrapper-run/v9-*.plan.json`

## Ограничения

host identity BLOCKED_EXTERNAL; in-band emulation residual; full monorepo tree
не пересобирался; Payment 65/66 сохранён; #17865 не переоткрывался; Split
Payments не реализовывался.
