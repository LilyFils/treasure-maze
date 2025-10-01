# Лабиринт Сокровищ

## Установка
poetry install

## Запуск игры
poetry run project

## Команды
help, map, go <dir>, open <obj>, use <item>, drop <item>, save, load, quit

## Тесты и стиль
poetry run ruff check .
poetry run pytest -q

## Сборка пакета (если требуется)
poetry build  # dist/*.whl и .tar.gz
