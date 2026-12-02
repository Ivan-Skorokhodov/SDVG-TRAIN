# Интеграция с SDVG Core 0.8.0

**Core baseline:** `Davidmasle/sdvg` main `b12ba8e1d13fe6ddd332215a585ceae9c5a7d7b2`,
tag `sdvg-core-v0.8.0`, local CI 2961 passed (owner-provided).

## Прочитанные контракты

- `docs/oracle_authority/LEGACY_COMPATIBILITY_AND_MIGRATION.md`;
- `docs/dev3_security_remediation/MEDUSA_EXTERNAL_ORACLE_CONTRACT.md`;
- `docs/integration/ORACLE_BROWNFIELD_FINAL_INTEGRATION.md`;
- `docs/onboarding/SCOPED_BASELINE_AUTHORITY.md`;
- `docs/RELEASE_STATUS.json` (research core, production trust not verified).

`DEVELOPER_MIGRATION.md` в корне Core 0.8.0 отсутствует; роль migration-контракта
выполняет `LEGACY_COMPATIBILITY_AND_MIGRATION.md`.

## Что используется из Core

- `OracleSpec` / `OracleObligation` и per-obligation evidence protocol;
- `authority_class=INDEPENDENT_BEHAVIORAL`;
- isolation evidence binding (`enforcement_tier=OS_ENFORCED`);
- разделение research/production trust и acceptance separation.

## Что не дублируется

- не добавляется второй Oracle lifecycle;
- не добавляется отдельный acceptance store;
- не заменяются `OracleSpec`/`OracleObligation`;
- не переписывается Core authority/approval;
- Medusa lab остаётся внешним controller-owned evaluator.

## Наследуемые ограничения Core

- production trust `NOT_VERIFIED`, research scope;
- TypeScript analysis syntactic/bounded;
- host-level security `NOT_VERIFIED`;
- real OpenCode dispatch disabled/blocked external.

## Medusa-специфичные ограничения

- `HOST_IDENTITY_ISOLATION_VERIFIED=false` (BLOCKED_EXTERNAL);
- `UNTRUSTED_MODEL_EXECUTION_READY=false` (same UID + in-band emulation residual);
- exact full monorepo tree `ab48769a` не пересобирался; exact — два package subtrees;
- `READY_FOR_AB=false`, `MAIN_AB_AUTHORIZED=false`.
