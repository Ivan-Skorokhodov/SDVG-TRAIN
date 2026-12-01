# Auditor handoff — Medusa readiness v3 (01.12.2026)

**PR:** https://github.com/Ivan-Skorokhodov/SDVG-TRAIN/pull/3
**Предыдущий известный head:** `262fea83c6da3d068b7a2723b54ea916e160fa70`
**Финальная ревизия:** git tag `pr3-final-v3-20261201`; точный commit hash — в `PROVENANCE.json` пакета.
**База:** `main` (`8a7861d6a68bb225adbfd208b15c7f93ddc9b48f`).
**Draft:** yes; `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.

**Medusa pin:** `9ae9e32ca558d3a7985f2ec8f655ac182276a450` / tree
`ab48769a7bf6ada3e29d21a51abf6b535d61e10e`, 2.23.0.
**Исторический pin:** `542caefc231959d2f98fefcea4291521b9aef94a` / tree
`070638fa47bd80671ab2f50d575387a021edd38f`, 2.22.7.

## Пакеты

- Public: `medusa_readiness_public_2026-12-01_v3.zip` + `SHA256SUMS`.
- Private: `medusa_readiness_private_2026-12-01_v3.zip` + `SHA256SUMS`.

Проверка:

```bash
cd PUBLIC && sha256sum -c SHA256SUMS
cd ../PRIVATE && sha256sum -c SHA256SUMS
```

## Что проверить независимо

1. Повторить `scripts/prepare-sdvg-refs --check` → `IDENTITY_MATCH` и
   `PATCH_MANIFEST_MATCH`.
2. Повторить `python3 -m unittest discover -s tests -p 'test_*.py'` → **34/34**.
3. Повторить Oracle v3 baseline/positive/two mutants по
   `PRIVATE/ORACLE_v3/README_RU.md`:
   - baseline → `BASELINE_NEGATIVE_CONFIRMED`;
   - positive → `CANDIDATE_PASS` 5/5;
   - `mutant-no-recovery` и `mutant-db-only` → `MUTANT_REJECTED`.
4. Повторить `run_protocol_controls.py` → 15/15 PASS; проверить, что `record`
   и `verdict` отклоняются, unauthorized scenario и replay отклоняются.
5. Повторить `run_isolation_controls.py` → 21/21 PASS; проверить build escape
   (`ENOENT`), read-only mounts, отсутствие private evaluator/observer DB,
   network/pid/cgroup ограничения.
6. Проверить `FINAL_READINESS_MATRIX.json`: H07 = `PARTIAL_PASS` (focused runtime
   PASS, full 20 GiB gate NOT_MET); текущий независимый аудит = `PENDING`.
7. Подтвердить `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.

## Точные identities

| Объект | Identity |
|---|---|
| Source commit / tree | `9ae9e32ca558d3a7985f2ec8f655ac182276a450` / `ab48769a7bf6ada3e29d21a51abf6b535d61e10e` |
| Observer protocol | v3 |
| `observer.py` | `03cd2048fa1df0694d3008193ec912b7a9b4dd701c48555dfef4f91b93ea05bb` |
| `run_independent.py` | `e6ba238b10d51b9a90586b02a1a3aa7ce5487a3cf953d8f4ff15656aea75fd87` |
| `spec.js` | `c611607069a4bad281cd2ef7dc35cdb83a223ad13fbf1b477eb60e136e741dc2` |
| `provider/index.js` | `61f8d9634c53dcb057e9f63c093bbeba76b0aff1d9155a5e5dd1463eded11093` |
| Evaluator manifest | `d41ca4763715…` (полный SHA в verdict) |
| Control manifest | `472cbb99865d…` (полный SHA в verdict) |

## Ограничения, которые нельзя обходить формулировками

- Same host UID: inner uid 65534 в user namespace, но host kernel uid = 1000.
  Это **не** separate host identity. Для неё нужен root/CAP_SETUID или setuid
  `newuidmap`/`newgidmap` с subuid/subgid, либо выделенный host user.
- cgroup v2 scope (`MemoryMax=8G`, `TasksMax=512`, `CPUQuota=200%`) проверен с
  host side; это реальный resource boundary, но не отдельная identity.
- Capability token observer'а читается candidate-кодом (same process). Жёсткая
  защита — отсутствие candidate-supplied verdict-фактов и независимое
  event/DB-сравнение; не заявлять токен как криптографическую границу.
- Historical independent audit 30.11 относится к `542caefc`, не к v3. Текущая
  v3 — self-verified и ждёт независимого acceptance.
- Payment 65/66 — upstream test/source contradiction; 66/66 не заявляется.
- Full Docker/monorepo 20 GiB не подтверждён. Focused native и Oracle — PASS.
- #17865 hard qualification закрыта как `REJECTED_AS_HARD`; не переоткрывать.
- Split Payments не реализовывался; coding models и main A/B не запускались.
