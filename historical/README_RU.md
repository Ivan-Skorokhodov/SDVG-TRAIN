# Исторические идентификаторы Medusa

Этот каталог сохраняет исходные идентификаторы и артефакты под их **оригинальной** identity. Он не переписывается при re-pin.

| Файл | Что это |
|---|---|
| `SOURCE_PIN_542caefc.json` | Исходный pre-issue base: commit `542caefc…`, tree `070638fa…`, Medusa 2.22.7, 53 Enterprise-пути. |
| `refs-542caefc.json` | Пять исторических currency-фикстур, построенных от `542caefc`. |
| `patches-542caefc.sha256` | SHA-256 диффов `base..ref` для исторического набора. |

**Текущий control pin:** `9ae9e32…` / tree `ab48769a…` (Medusa 2.23.0, core MIT).
**Почему сохранено:** независимый аудит и предыдущая квалификация ссылаются на `542caefc`; их evidence должно оставаться проверяемым. Новые файлы `sdvg/refs.json`, `sdvg/patches.sha256` и `source.env` относятся к re-pin и не заменяют историю.

Проверка исторического набора (при наличии исходного пакета квалификации):

```bash
sha256sum -c historical/patches-542caefc.sha256  # только для сверки имён, не файлов
```

Исторические commit/tree OID и пять сценариев воспроизведены в
`MEDUSA_QUALIFICATION/EVIDENCE/refs-reproduction.log` независимого пакета.
