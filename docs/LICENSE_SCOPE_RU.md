# License scope — Medusa control pin `9ae9e32`

Дата: 01.12.2026. Это техническая проверка применимых файлов и условий, **не юридическое заключение**.

## 1. Применимые документы

- `LICENSE` — MIT для репозитория, кроме Enterprise Materials.
- `ENTERPRISE-LICENSE.md` — перечень Enterprise Materials и требование отдельного коммерческого соглашения.
- `package.json` каждого пакета — поле `license`.

На control pin `9ae9e32`:

| Компонент | Лицензия |
|---|---|
| `@medusajs/payment` 2.23.0 | MIT |
| `@medusajs/core-flows` 2.23.0 | MIT |
| `@medusajs/framework` 2.23.0 | MIT |
| `@medusajs/utils`, `@medusajs/types`, `@medusajs/medusa` | MIT |
| `packages/modules/rbac/` | Enterprise |
| `packages/modules/providers/auth-oidc/` | Enterprise |
| `packages/modules/audit/` | Enterprise |

Payment-путь и core-flows payment **не** входят в Enterprise. Framework build больше не компилирует Enterprise `policies` как Enterprise-материал: после relicense эти файлы MIT.

## 2. Что было на историческом `542caefc`

53 Enterprise-пути, включая `packages/core/framework/src/policies/`, `packages/core/utils/src/policies/`, RBAC/OIDC/Audit. Framework build компилировал `policies`, поэтому полный build не был MIT-only. Исторический пакет сохранён в `historical/`.

## 3. Одноразовое внутреннее исследование

Намерение «one-time internal research on a fork, no commercial deployment» **само по себе не даёт** прав на Enterprise Materials. На control pin Enterprise-код не нужен для Payment/Core-Flows и не включается:

- не включать RBAC/OIDC/Audit feature flags;
- не использовать `setTestLicense([...])` как коммерческое право;
- не распространять Enterprise-код;
- не обходить license validation.

Для control-задачи это не требуется.

## 4. Остаточная неопределённость

- Юридический эффект later relicense на earlier snapshot `542caefc` не проверен юристом; поэтому используется re-pin, а не ссылка на later commit.
- Если владелец захочет использовать именно `542caefc`, нужен отдельный commercial scope или проверенный MIT-срез.
- Тестовая лицензия в корневом HTTP harness относится к HTTP/full-app harness, не к payment module suites.

## 5. Вывод

Для `CALIBRATION_CONTROL` на `9ae9e32` применимый scope — **MIT core + отказ от Enterprise-функций**. Это достаточно для Payment/Core-Flows тестов и не требует коммерческого соглашения. Enterprise-пути не входят в build/test path и не должны включаться.
