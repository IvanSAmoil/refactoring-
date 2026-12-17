# Warehouse Billing Refactoring

Учебный проект по рефакторингу легаси-сервиса складского биллинга.

## Запуск

```powershell
python -m pip install ruff radon pytest
python main.py
```

Запуск тестов:

```powershell
python -m pytest
python -m ruff check .
python -m ruff format --check .
```

Установка Quality Gate:

```powershell
powershell -ExecutionPolicy Bypass -File scripts/install_hooks.ps1
```

Hook запускает Ruff и pytest и блокирует коммит при ошибках.

## Архитектура v2

- `warehouse/models.py` — dataclass-модели товара, строки и заказа.
- `warehouse/strategies.py` — словари скидок и способов доставки.
- `warehouse/services.py` — бизнес-логика и проверка инвариантов.
- `warehouse/storage.py` — JSON-хранилище через контекстный менеджер.
- `warehouse/cli.py` и `main.py` — точка ввода и вывода.

Поведение v1 сохранено: скидки уменьшают товарную сумму, налог рассчитывается
после скидки, стоимость доставки добавляется поверх налога и субтотала.

## Метрики

| Метрика | Было (v1) | Стало (v2) |
|---|---:|---:|
| Предупреждения Ruff (выбранные правила) | 8 | 0 |
| Максимальная цикломатическая сложность (radon) | 19 | 12 |
| Количество модулей Python | 1 | 7 |

Точная метрика производится командами:

```powershell
ruff check . --output-format concise
radon cc -s -n A .
```

## GitHub-процесс

До публикации в удалённый репозиторий должны быть созданы три Issue:

1. `#1 Добавить защитную сетку pytest`
2. `#2 Декомпозировать God-модуль и устранить дублирование`
3. `#3 Настроить Ruff, форматирование и pre-commit`

Для каждой задачи создаётся отдельная ветка, изменения проходят Pull Request
и сливаются в `main`. В локальной истории используются ветки и merge-коммиты
с теми же границами задач.
