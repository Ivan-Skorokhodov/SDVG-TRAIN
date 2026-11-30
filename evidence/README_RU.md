# Evidence index — 01.12.2026

| Путь | Что доказывает |
|---|---|
| `repin-identity-check.log` | `prepare-sdvg-refs` воспроизводит исторический и текущий `refs.json` (`IDENTITY_MATCH`); патчи `542caefc` и `9ae9e32` совпадают. |
| `harness-tests-20261201.log` | 27/27 harness-тестов на текущем дереве. |
| `isolation-negative-controls-20261201.log` | bwrap negative controls: net blocked, private masked, source ro, no `.git`. |
| `resource-profile-*/profile.json` | Read-only ресурсный профиль: focused gate false, 1.34 GiB free, 2.26 GiB RAM. |
| `check-repin.log` | Статическая согласованность source.env, SOURCE_PINS, qualification, control, refs; PASS. |
| `source-fetch-attempt-20261201.log` | Попытка `source fetch`; DNS fail, checkout не создан; pin не затронут. |
| `pr3.json` | GitHub API snapshot PR #3 (open, base PR2, head, mergeable). |
| `resource-profile-*/SHA256SUMS` | Хеши профиля. |

Проверка:

```bash
cd evidence
sha256sum -c SHA256SUMS
```
