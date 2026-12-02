# Auditor handoff — Medusa lab v6 (02.12.2026)

**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущая v5-ревизия:** `1307b953617f0ccb0f07a9f7f68eefca25796dda`
**Новая ревизия:** tag `pr3-final-v6-20261202` (точный commit — цель аннотированного тега; см. `PROVENANCE.json` и GitHub).
**База:** `main` `8a7861d6a68bb225adbfd208b15c7f93ddc9b48f`.
**Core baseline:** `Davidmasle/sdvg` `b12ba8e1…` / `sdvg-core-v0.8.0`.
**Флаги:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

## Что проверять независимо

1. `sha256sum -c SHA256SUMS` в PUBLIC, PRIVATE и вложенных evidence.
2. Exact source: package subtree SHAs:
   - payment `2db3618a553bea5cdcae068edce11604c04e56f5`;
   - core-flows `10ebed8ff5018ba343784d6a4858f25a9b6b0fe0`;
   - upstream tree `ab48769a…`.
3. Arbitrary candidate path:
   - `build_candidate.py --repo <candidate-repo> --ref <ref> --base <verified-base> --out <build>`;
   - проверить `candidate.json`: commit/tree/package_subtrees/source+dist manifest;
   - `run_independent_v5.py --candidate-package <build>/packages --mode <mode> --out <out>`.
4. Core wrapper:
   - `medusa_external_wrapper.py <plan> <out>` → 5 JSON-строк, по одной на obligation;
   - positive 5/5 PASS; baseline concurrent FAIL; мутанты отклонены.
5. Tamper:
   - изменённый evaluator manifest → `ERROR`;
   - изменённый build manifest → `ERROR`.
6. Combined forgery:
   - `run_combined_forgery_v5.py` → `FABRICATION_REJECTED` (out-of-band/DB-only).
7. Isolation:
   - `candidate_process_probe`: observer socket/state/capabilities absent;
   - protocol 20/20, isolation 21/21, execution gate 13/13, symlink 8/8;
   - harness 34/34, confidentiality 3/3.
8. Host identity:
   - `HOST_IDENTITY_ISOLATION_VERIFIED=false`, `BLOCKED_EXTERNAL`;
   - отсутствуют `newuidmap`/`newgidmap`; `sudo` требует пароль;
   - точные команды — в `ISOLATION_EVIDENCE.json`.

## Локальные пути v6 (для повторного прогона)

- runtime: `/tmp/opencode/medusa-npm`
- scoped source repo: `/tmp/opencode/medusa-candidate`
- builds: `/tmp/opencode/candidate-build/{base,positive,mutant-db-only,mutant-no-recovery}`
- evaluator: `/tmp/opencode/medusa-npm/oracle-v5`
- exact source: `/tmp/opencode/medusa-exact`
- wrapper plans: `/tmp/opencode/wrapper-run/*.plan.json`

## Критерии приёмки

- exact-source baseline/positive/mutants — `child_rc=0`, `COMPLETED`;
- positive 5/5, baseline concurrent FAIL, мутанты поведенчески rejected;
- wrapper per-obligation PASS/FAIL соответствует поведению;
- tamper/fabrication rejected;
- нет новых blocking findings, кроме документированных:
  `HOST_IDENTITY_ISOLATION_VERIFIED=false` (BLOCKED_EXTERNAL) и in-band
  emulation residual.

## Ограничения

- exact full monorepo tree `ab48769a` не пересобирался; exact — два package subtrees;
- published `@medusajs/*@2.23.0` dependency closure;
- host identity BLOCKED_EXTERNAL;
- in-band emulation residual; `UNTRUSTED_MODEL_EXECUTION_READY=false`;
- Payment 65/66 сохранён; #17865 не переоткрывался; Split Payments не реализовывался.
