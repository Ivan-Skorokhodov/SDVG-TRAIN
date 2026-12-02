# Oracle #17865 — hardening v2 (HISTORICAL)

> **HISTORICAL / v2.** Текущая граница — [Oracle v3](ORACLE_V3_HARDENING_RU.md).
> В v2 observer принимал `record`; это заменено protocol v3. Числа harness ниже
> приведены к фактическим 34/34; старые 27/30/32 — historical.

Дата: 01.12.2026. Ревизия до этого коммита: `58e7ff39260e137c6551b64848aa65ec6bd94c14`.

## Что закрыто

| Finding | Решение | Evidence |
|---|---|---|
| `ISO-BUILD-ESCAPE` | Candidate build выполняется в bwrap user/net/mount sandbox; host private paths, supervisor и observer state не монтируются; `/work` — единственный writable mount. | `evidence/build-negative-controls-v2-20261201.log`, `evidence/tamper-negative-controls-v2-20261201.json` |
| `ORACLE-DB-TRUST` | Provider state, scenario records и event log перенесены в evaluator-owned SQLite вне candidate mount; candidate получает только Unix socket. Verdict считает supervisor по observer rows; child Jest и app DB не являются verdict source. | `evidence/independent-oracle-v2-20261201.json` |
| `ISO-IDENTITY` | Candidate build и runtime — uid/gid 65534 в user namespace, без host private paths. Separate host UID остаётся production-требованием; текущая граница — same-UID host + bwrap, что явно зафиксировано. | `evidence/independent-negative-controls-v2-20261201.log`, `evidence/build-negative-controls-v2-20261201.log` |
| `READINESS-STATUS-CONTRADICTION` | `READINESS_MATRIX.json`, `READINESS_MATRIX_RU.md`, `control-17865.json`, `qualification-17865.json` синхронизированы с фактическими 34/34 harness, focused runtime и Oracle v2. | `tests/test_pin_separation.py`, `READINESS_MATRIX.json` |
| `PATCH-HASH-AMBIENT-CONFIG` | `scripts/prepare-sdvg-refs` фиксирует `core.abbrev=8`, `diff.algorithm=myers`, `diff.noprefix=false`, `diff.mnemonicPrefix=false`, `core.quotePath=true`; recorded patch SHA воспроизводим. | `evidence/git-diff-config-20261201.log` |
| Standalone Jest verifier | Классифицирован как `DIAGNOSTIC_ONLY`; не используется как trust boundary. | `README_RU.md` evidence/index, private ORACLE README |

## Проверки

- Baseline: `BASELINE_NEGATIVE_CONFIRMED` (`concurrent=false`, preservation/guest/idempotent/failure=true).
- Positive CAS: `CANDIDATE_PASS` 5/5.
- Mutants: `no-recovery` и `db-only` — `MUTANT_REJECTED`.
- Build escape probe: candidate build script попытался записать в
  `/tmp/opencode/independent_oracle/supervisor/BUILD_ESCAPE`; внутри sandbox
  путь отсутствует, build завершился `ENOENT`, маркер на host не появился.
- Verdict manipulation probe: candidate создал fake rows в
  `oracle_scenario`/`oracle_provider_holders` своего app DB; observer SQLite
  находится вне app DB, verdict остался `CANDIDATE_FAIL`.
- Runtime negative controls: 14/14 PASS; build negative controls: 7/7 PASS.

## Что не изменилось

- Повторно использованы ранее полученные focused runtime evidence:
  Payment 65/66 (upstream test/source contradiction), Workflow 35/39
  (4 upstream skip), 5 currency refs, harness 34/34.
- Повторены только затронутые Oracle controls.
- `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`, `production_trust=false`.
- Production isolation с отдельным host UID/host, cgroup и gateway allowlist —
  `DESIGN ONLY`; same-UID host остаётся документированным ограничением.
- Ранее опубликованный evaluator research считается постоянно раскрытым;
  public history не переписывалась без отдельной авторизации владельца.
