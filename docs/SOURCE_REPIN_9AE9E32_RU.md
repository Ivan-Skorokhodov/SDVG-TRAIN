# Re-pin Medusa на MIT-совместимый snapshot `9ae9e32`

Дата: 01.12.2026. Статус: **source pin обновлён; runtime revalidation — `NOT_RUN` (INFRA_BLOCKED)**.

## 1. Идентичность

| Поле | Значение |
|---|---|
| Repo | `https://github.com/medusajs/medusa` |
| Commit | `9ae9e32ca558d3a7985f2ec8f655ac182276a450` |
| Tree | `ab48769a7bf6ada3e29d21a51abf6b535d61e10e` |
| Parent | `a41d380b0e06e3bef04a30c4aed94a6942ed12d8` |
| Date | `2026-11-24T20:12:55Z` |
| Subject | `chore: license core packages under MIT only (#17990)` |
| Version | `2.23.0` |
| License | core MIT; Enterprise только RBAC / OIDC / Audit |

Источник: GitHub commits API + raw `ENTERPRISE-LICENSE.md` на commit и на `develop`; commit является ancestor `develop` (64 коммита позади, 0 впереди на момент проверки).

## 2. Почему это самый ранний подходящий MIT snapshot

`9ae9e32` — сам коммит перелицензирования. Предыдущий parent `a41d380b…` ещё содержит Enterprise-ограничения на core. Более поздний `develop` не нужен: он не даёт лицензионного выигрыша и увеличивает diff. Поэтому выбран `9ae9e32`, а не latest develop.

Коммит меняет только лицензионные файлы, README и `license` в `package.json`; кода Payment/Core-Flows он не меняет. Это подтверждается списком файлов коммита (24 файла: LICENSE/package.json/README/changeset).

## 3. Лицензионный scope

На `542caefc` было **53** Enterprise-пути, включая `packages/core/framework/src/policies/`. На `9ae9e32` осталось **3**:

- `packages/modules/rbac/`
- `packages/modules/providers/auth-oidc/`
- `packages/modules/audit/`

`@medusajs/framework`, `@medusajs/core-flows`, `@medusajs/payment`, `@medusajs/utils`, `@medusajs/types`, `@medusajs/medusa` — MIT 2.23.0. Payment и core-flows payment не входят в Enterprise. Feature flags RBAC/OIDC/Audit не включаются; тестовая лицензия не считается коммерческим правом.

**Остаточная неопределённость:** юридический эффект later relicense на earlier snapshot не проверен юристом; поэтому re-pin, а не ссылка на later commit для старого tree.

## 4. Неизменность #17865 behavior

Bug-closure файлы побайтно совпадают на `542caefc`, `9ae9e32` и `develop`:

| Файл | Blob OID |
|---|---|
| `create-payment-session.ts` | `805b38a3bc8a364521cb7225e85d224fc81192a7` |
| `payment-module.ts` | `462ff90e8a7230806d5be48e1c816f320e3d53b8` |
| `try-create-payment-session.ts` | `885732991a06cb7fd3f51a974940e070bacb530f` |
| payment integration spec | `23d3255d6b29b667c8f729d2a6259c541d0fa43c` |
| `acquire-lock.ts` | `05cbf5a0e0ca687c856cefffb6f9e23ae0dd6680` (на `develop` уже другой) |

`replaceAccountHolder` по-прежнему без lock и с безусловным delete; ветка `account-holder-not-found` по-прежнему без customer+provider lock. Upstream-фикса нет.

## 5. Dependencies: что изменилось

Версии выросли с `2.22.7` до `2.23.0`; это не только license-only на уровне всего дерева. Для payment/framework/core-flows:

- `@medusajs/*` peer/dev версии → `2.23.0`;
- framework: `express ^4 → ^5`, `connect-redis 5 → 11`, `@opentelemetry/sdk-trace-node` export → `sdk-trace`;
- payment runtime `stripe ^23.1.0` не менялся в видимом diff.

**Следствие:** bug-файлы идентичны, но runtime 2.23.0 может отличаться от 2.22.7. Поэтому 66/3 и сценарии нужно перепрогнать на новом pin; текущий статус — `NOT_RUN` из-за ресурсов. Нельзя выдавать re-pin за проверенный runtime.

## 6. Контрольные сценарии

Пять currency-фикстур перегенерированы от нового base:

| Ref | New commit | New tree |
|---|---|---|
| base | `9ae9e32…` | `ab48769a…` |
| docs-only | `ea32dfd…` | `eafbc47a…` |
| safe-refactor | `1b0de83…` | `d5e092b2…` |
| currency-regression | `8ec6a7b1…` | `bacdd9d8…` |
| test-only | `3bb76f4…` | `0202a99b…` |
| masked-regression | `3832acd…` | `3884cbb9…` |

`sdvg/patches.sha256`:

```
ec0f1298950a343a52b3d39e2ca5674b41b88e3b96b8d27ec04eadaa70b023c9  base..docs-only
b2808104953e2710d1bcdc37c9e7f0d907c3c8afe19952692b23da5de0296b49  base..safe-refactor
2683a292c9dffe29adfcabd466ed90796fc12ee105710fa5802222e68d8949cb  base..currency-regression
1b15d0e7e06bed6268be9268fa99cf620a17bb4e54d462b8875c22e275cd60d7  base..test-only
94f41d1d5f4e4ff22a8e1c3d9ac7b44e7bbfd7f2ec07aeaaf0bb982f3527de82  base..masked-regression
```

Эти SHA-256 **побайтно совпадают** с историческим набором от `542caefc` (`historical/patches-542caefc.sha256`). То есть re-pin не изменил ни один контрольный diff.

## 7. Метод и воспроизводимость

Полный `prepare-sdvg` требует checkout ~500 MiB и второго такого же temp-репозитория; на текущем хосте это не помещается. Добавлен `scripts/prepare-sdvg-refs`, который строит те же commit/tree из tree-объектов:

```bash
./scripts/prepare-sdvg-refs \
  --repo /path/to/medusa-partial-clone \
  --base 9ae9e32ca558d3a7985f2ec8f655ac182276a450 \
  --cases sdvg/cases.json \
  --out sdvg/refs.json \
  --patches-out sdvg/patches.sha256
```

Проверка эквивалентности:

- на историческом base `542caefc` скрипт с `--check historical/refs-542caefc.json` даёт `IDENTITY_MATCH`;
- на новом base `9ae9e32` — `IDENTITY_MATCH` с `sdvg/refs.json`;
- `base..ref` patch SHA-256 совпадают между двумя base.

Это доказывает, что lightweight-метод эквивалентен полному `prepare-sdvg` по идентичностям и диффам.

## 8. Историческое evidence

`historical/SOURCE_PIN_542caefc.json`, `historical/refs-542caefc.json`, `historical/patches-542caefc.sha256` сохранены. Они не перезаписываются и остаются проверяемыми по исходным OID. `AUDIT_RU.md` — исторический документ.

## 9. Остаточные риски

1. Runtime 2.23.0 не прогнан: 66/3, сценарии и concurrency repro — `NOT_RUN`.
2. Dependency changes (express 5, connect-redis 11) могут потребовать правок harness; это не license-only.
3. Node engine: проверить `>=22.22.0` для 2.23.0; Docker image уже pinned.
4. Юридическая интерпретация relicense для старых snapshot — не проверена юристом; re-pin выбран как технически чистый путь.
5. `9ae9e32` — после issue; это допустимо для control, но не является «pre-issue» base. Историческая pre-issue identity сохранена отдельно.
