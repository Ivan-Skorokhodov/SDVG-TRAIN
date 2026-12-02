> **Исторический документ v3.** Актуальная remediation — `FINAL_V4_REMEDIATION_RU.md`; readiness — `FINAL_READINESS_MATRIX.json` / `READINESS_MATRIX_RU.md`. B3 residual и v4 controls описаны там.

# Oracle #17865 — hardening v3

Дата: 01.12.2026. Предыдущий head: `262fea83c6da3d068b7a2723b54ea916e160fa70`.

## Что изменено относительно v2

| Finding | Решение v3 | Evidence |
|---|---|---|
| Observer принимал candidate-supplied `record` | Операция `record` удалена. Verdict использует только provider event log и supervisor-side чтение application DB. | `OBSERVER_PROTOCOL_SECURITY.json`, `evidence/observer-protocol-security-v3-20261201.json` |
| Любой scenario id принимался | Supervisor предрегистрирует nonce + 5 scenario id + capability tokens; неизвестный scenario отклоняется до мутации состояния. | protocol controls: `UNAUTHORIZED_SCENARIO` |
| Нет replay/duplicate защиты | Уникальный `req` id; повтор отклоняется. | `REPLAY_DUPLICATE_REQUEST` |
| Нет lifecycle | `new -> armed -> active -> sealed`; `arm` один раз; `mark_stale` один раз; sealed отклоняет всё. | `ARM_TWICE`, `MARK_STALE_AGAIN` |
| Verdict по child data | Child Jest и candidate app DB не являются verdict source; verdict — event log + независимый DB read. | baseline/positive/mutants |
| Build/runtime boundary | bwrap user/net/mount/pid/ipc/uts/cgroup-try, `cap-drop ALL`, `prlimit`, delegated systemd cgroup v2 scope. | `ISOLATION_NEGATIVE_CONTROLS.json` |
| Build escape | Probe пишет в host private path → `ENOENT`; маркер на host отсутствует. | build-escape evidence |
| Same-UID | Явно: inner uid 65534, host uid 1000; separate host identity не заявляется. | isolation JSON |

## Проверки

- Baseline: `BASELINE_NEGATIVE_CONFIRMED` (`concurrent=false`, 4/5 preserve).
- Positive CAS: `CANDIDATE_PASS` 5/5.
- `no-recovery` mutant: `MUTANT_REJECTED`.
- `db-only` mutant: `MUTANT_REJECTED`.
- Observer protocol forgery: `unknown op 'record'`, `unknown op 'verdict'`,
  `unknown scenario`; verdict `CANDIDATE_FAIL`.
- Verdict forgery: fake `/work/verdict.json` и fake app-DB rows игнорируются;
  verdict `CANDIDATE_FAIL`.
- Protocol controls: 15/15 PASS.
- Isolation controls: 21/21 PASS.
- Harness: 34/34 PASS.
- Payment: 65 PASS / 1 FAIL (upstream test/source contradiction; 66/66 не
  заявляется).

## Ограничения

- Same host UID; production separate UID/host, host-level egress allowlist и
  cgroup delegation на реальном arm host — `DESIGN ONLY`.
- Capability token observer'а не является секретом от candidate-кода в том же
  процессе; это defense-in-depth. Жёсткая защита — отсутствие
  candidate-supplied verdict-фактов.
- Full Docker/monorepo 20 GiB profile не подтверждён.
- Текущий независимый аудит v3 не выполнялся; historical audit относится к
  `542caefc`.
- `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.
- #17865 остаётся `REJECTED_AS_HARD` / `CALIBRATION_CONTROL`; Split Payments не
  реализовывался.
