# Раскрытие evaluator research — #17865

Дата: 01.12.2026.

Приватный evaluator plan #17865 был ранее опубликован в Git-истории PR #3
(commit `fb64a411ec14ee6d77fdfd748adc2a9e519c7d27`) и удалён из текущего дерева
в `75ddd19bab30405c92a509cae796e155674b072b`.

**Решение:** считать этот материал постоянно раскрытым. Public history не
переписывается без отдельной авторизации владельца. Это не отменяет требования
к candidate export:

- candidate получает только `git archive` точного tree, без `.git`;
- network egress к GitHub и поисковикам должен быть заблокирован;
- private evaluator, positive patch, mutants и expected outputs не монтируются
  в candidate и не входят в public package;
- если владелец потребует history rewrite, это отдельное решение с отдельным
  impact assessment.

Текущий public PR не содержит positive patch, expected outputs, mutant source
или private evaluator. Historical disclosure учитывается как ограничение
fairness для hard-A/B; для `CALIBRATION_CONTROL` оно документировано.
