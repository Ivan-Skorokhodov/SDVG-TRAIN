> **Исторический документ v4.** Актуальная remediation — `FINAL_V5_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`.

# Oracle #17865 — hardening v4

Дата: 01.12.2026. Предыдущий reviewed head: `33c7427d656bb8651324ee6d84b6f708ee770346`.
Новая ревизия: tag `pr3-final-v4-20261201`.

## Что изменено относительно v3

| Finding | Решение v4 | Evidence |
|---|---|---|
| B1: fail-open verdict | `execution_gate.py`: `CANDIDATE_PASS` требует `child_rc==0`, `jest.success=true`, точные 5 assertion identities/counts, отсутствие timeout/OOM/sandbox; infra → `NOT_VERIFIED` | `EXECUTION_CONTROLS.json` 13/13 |
| B2: host-side symlink copy | Удалён recursive host-copy; sandbox build tree = candidate tree; `safe_export.py` отклоняет symlinks/special/traversal; runtime audit | `SYMLINK_ESCAPE_CONTROLS.json` 8/8 |
| B3: candidate-controlled observations | Admin/provider capabilities разделены; admin не в child env; supervisor arms и администрирует внешне; app DB least-privilege | `PROTOCOL_CONTROLS.json` 20/20; `COMBINED_FORGERY_CONTROL.json` |

## Важно: B3 не закрыт полностью

Combined control показывает `RESIDUAL_FORGERY_POSSIBLE`: candidate с provider
capability и записью в app DB всё ещё может сфабриковать observation set.
Причина — Medusa загружает payment module в тот же процесс, что provider.
Полное закрытие требует process/UID-separated module host и отдельного
host identity. `UNTRUSTED_MODEL_EXECUTION_READY=false`.

## Проверки

- Execution gate: **13/13 PASS**.
- Protocol controls: **20/20 PASS** (включая capability split).
- Isolation controls: **21/21 PASS**.
- Symlink escape controls: **8/8 PASS**.
- Combined forgery: **RESIDUAL_FORGERY_POSSIBLE**.
- Harness: **34/34 PASS**.
- Real Medusa v4 positive/baseline/mutant rerun: **NOT_RUN** (нет pinned
  checkout/node_modules/PG в этой сессии).

## Ограничения

- Same host UID; separate host identity не реализована.
- B3 residual (same-process provider capability).
- Full Docker/monorepo 20 GiB не подтверждён.
- Payment 65/66 сохранён (upstream contradiction).
- `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.
