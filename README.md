# Лабиринт Сокровищ

Небольшая консольная игра: исследуй комнаты, реши простую загадку на клавиатуре и открой сундук ключом.

## Требования и установка
- Python 3.11+
- Poetry

```bash
poetry install

## Запуск

poetry run project
# альтернатива, если не настроен консольный скрипт:
# poetry run python -m src.main
# или: poetry run python main.py

## Команды в игре

- help — список команд
- look — осмотреть комнату
- go <n|s|e|w> — перейти (направления: n/s/e/w)
- take <item> — взять предмет
- examine <thing> — осмотреть предмет/цель
- use keypad или use <item> on <target> — использовать
- inv — инвентарь
- quit — выход

## Мини-прохождение (до победы)

look
take rusty_key
go east
use keypad
10
go east
use rusty_key on treasure_chest

## Тесты и стиль

poetry run ruff check .
poetry run pytest -q

## Демонстрация

Запись полного цикла от запуска до победы:  
(Asciinema недоступен на Windows. Все шаги запуска и прохождения приведены выше.)
