> **Исторический документ v3.** Актуальная remediation — `FINAL_V4_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`. B3 residual и v4 controls описаны там.

# Итоговый отчёт: Medusa readiness v3, Oracle #17865 и изоляция

**Дата:** 01.12.2026.
**Репозиторий:** `https://github.com/Ivan-Skorokhodov/SDVG-TRAIN`.
**PR:** #3. **Предыдущий известный head:** `262fea83c6da3d068b7a2723b54ea916e160fa70`.
**Финальная ревизия:** git tag `pr3-final-v3-20261201` (точный hash — в
`PROVENANCE.json` пакета).
**Статус:** `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`,
`hard_candidate=false`, `calibration_control=true`, `production_trust=false`.

## 1. Одной фразой

Наблюдатель #17865 переведён на protocol v3: candidate не может передать
семантическое наблюдение, verdict строится из независимого provider-event log
и отдельного чтения application DB. Build/runtime усилены bwrap-неймспейсами,
`cap-drop ALL`, `prlimit` и delegated systemd/cgroup v2 scope. 15/15 protocol
controls, 21/21 isolation controls, baseline-negative, positive 5/5 и оба
мутанта переподтверждены; build escape и verdict forgery отклонены. Отдельная
host identity не заявляется — same host UID.

## 2. Security delta

Подробно: `FINAL_SECURITY_DELTA_RU.md`.

| Направление | Результат v3 |
|---|---|
| Observer trust boundary | `record` удалён; предрегистрация сценариев; token; replay/lifecycle guard; verdict = events + DB |
| Observer protocol manipulation | 15/15 controls PASS; `CANDIDATE_FAIL` |
| Verdict forgery | fake `/work/verdict.json` и fake app-DB rows игнорируются; `CANDIDATE_FAIL` |
| Build/runtime isolation | 21/21 controls PASS; build escape `ENOENT` |
| Separate host identity | `NOT_IMPLEMENTED`; same host UID, точное внешнее требование зафиксировано |
| Resource boundary | cgroup v2 `MemoryMax=8G`, `TasksMax=512`, `CPUQuota=200%` + `prlimit` |

## 3. Source, license и Oracle

- Source: `9ae9e32ca558d3a7985f2ec8f655ac182276a450` / tree
  `ab48769a7bf6ada3e29d21a51abf6b535d61e10e`, Medusa 2.23.0.
- License: core MIT; Enterprise только `rbac`, `auth-oidc`, `audit`; не
  включаются.
- Историческая identity `542caefc` / `070638fa` / 2.22.7 сохранена.
- Oracle v3 identities: evaluator manifest `d41ca476…`, control manifest
  `472cbb99…`; файловые SHA-256 — в `FINAL_READINESS_MATRIX.json`.
- Baseline: `BASELINE_NEGATIVE_CONFIRMED` (concurrent=false, 4/5 preserve).
- Positive: `CANDIDATE_PASS` 5/5 (`865f74bd` / `42e9aafa`).
- Mutants: `no-recovery` (`b0c42953`) и `db-only` (`b0b0bcc0`) —
  `MUTANT_REJECTED`.

## 4. Evidence consistency

| Пункт | Каноническое значение |
|---|---|
| Harness | **34/34 PASS** (3.38 s warm run) |
| Payment | **65 PASS / 1 FAIL** — upstream test/source contradiction; 66/66 не заявляется |
| Workflow | 35 PASS / 0 FAIL / 4 upstream skip |
| Approved obligations | `APPROVED`; initial approval повторно не требуется; scored arm — нет |
| H07 | `PARTIAL_PASS`: focused runtime PASS; full Docker 20 GiB `NOT_MET` |
| Historical resources | 2.9 GiB working set / 855 MiB Oracle peak — historical |
| Current resources | 8G cgroup; 15.7–22.7 s Oracle child; 3.9 GiB RAM available; 7.2 GiB disk free |
| Historical audit | `INCONCLUSIVE_FOR_HARD` на `542caefc` (30.11) |
| Current audit | `AWAITING_INDEPENDENT_ACCEPTANCE`; self-verified |
| Hard candidate #17865 | `REJECTED_AS_HARD`, сохранён |

## 5. Что не делалось

- Не переоткрывалась task qualification #17865.
- Не реализовывался Split Payments.
- Не запускались coding models и main A/B.
- Не переписывалась публичная Git history; ранее раскрытый evaluator research
  считается раскрытым.
- Не заявлялась separate host identity, production trust или 66/66.

## 6. Доставка

- `FINAL_SECURITY_DELTA_RU.md`
- `OBSERVER_PROTOCOL_SECURITY.json`
- `ISOLATION_NEGATIVE_CONTROLS.json`
- `FINAL_READINESS_MATRIX.json`
- `AUDITOR_HANDOFF_RU.md`
- Public/Private packages с `SHA256SUMS` (вне Git worktree).

**Итог:** лабораторные security/readiness блокеры закрыты в пределах доступных
непривилегированных границ; финальная независимая приёмка и production
isolation остаются внешними шагами.
