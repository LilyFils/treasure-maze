# Общие константы и тексты
GAME_TITLE = "Лабиринт Сокровищ — демо"

SUPPORTED_COMMANDS = {
    "help": "показать доступные команды",
    "look": "осмотреться в текущей комнате",
    "go":   "идти: go <north|south|east|west> (сокр.: n/s/e/w)",
    "examine": "осмотреть предмет/цель: examine <thing>",
    "take": "взять предмет: take <item>",
    "use":  "использовать предмет: use <item> on <target>",
    "drop": "выбросить предмет: drop <item>",
    "inv":  "показать инвентарь",
    "open": "открыть цель: open <target>",
    "map": "показать мини-карту",
    "quit": "выйти из игры",
    "save": "сохранить игру",
    "load": "загрузить игру",

}

SAVE_FILE = "save.json"

# Псевдорандом (LCG) и шанс события
RNG_A = 1103515245
RNG_C = 12345
RNG_M = 2 ** 31
EVENT_PROBABILITY = 25  # шанс, % что после шага что-то случится


# Имена предметов/целей
ITEM_RUSTY_KEY = "rusty_key"
TARGET_TREASURE_CHEST = "treasure_chest"

# Идентификаторы комнат
START_ROOM_ID = "start"
HALL_ROOM_ID = "hall"
VAULT_ROOM_ID = "vault"

# Карта
ROOMS = {
    START_ROOM_ID: {
        "name": "Пыльная комната",
        "desc": "Ты в пыльной комнате. Путь ведёт на восток в коридор.",
        "items": [ITEM_RUSTY_KEY],
        "targets": [],
        "exits": {"east": HALL_ROOM_ID},
    },
    HALL_ROOM_ID: {
        "name": "Узкий коридор",
        "desc": (
            "Тусклый коридор. На стене видна цифровая клавиатура (keypad). "
            "Кажется, на востоке запертая дверь."
        ),
        "items": [],
        "targets": ["keypad"],
        "exits": {"west": START_ROOM_ID},  # east добавим после отгадки
    },
    VAULT_ROOM_ID: {
        "name": "Комната сокровищ",
        "desc": "Сводчатая комната. В центре стоит сундук (treasure_chest).",
        "items": [],
        "targets": [TARGET_TREASURE_CHEST],
        "exits": {"west": HALL_ROOM_ID},
    },
}

WIN_MESSAGE = "🎉 Сундук открыт! Ты нашла сокровища. Победа!"
