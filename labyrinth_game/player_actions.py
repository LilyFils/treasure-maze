import json

from .constants import (
    ITEM_RUSTY_KEY,
    ROOMS,
    SAVE_FILE,
    START_ROOM_ID,
    SUPPORTED_COMMANDS,
    TARGET_TREASURE_CHEST,
    VAULT_ROOM_ID,
    WIN_MESSAGE,
)
from .utils import format_inv, random_event, split_command

# описания объектов для examine
DESCRIPTIONS = {
    "rusty_key": "Ржавая ключ-карточка. Похоже, открывает что-то ценное.",
    "treasure_chest": "Тяжёлый сундук с кодовым замком. Кажется, нужен ключ.",
    "keypad": "Клавиатура с мигающим дисплеем. Просит решить простой пример.",
}

# сокращения направлений
DIR_ALIASES = {"n": "north", "s": "south", "e": "east", "w": "west"}


def new_game_state():
    return {
        "room": START_ROOM_ID,
        "inventory": set(),
        "won": False,
        "awaiting_answer": False,
        "expected": set(),
        "on_success_msg": "",
        "door_open": False,  # ← новый флаг
        "rng": 123456789,
    }


def do_help() -> str:
    lines = ["Доступные команды:"]
    for cmd, desc in SUPPORTED_COMMANDS.items():
        lines.append(f"- {cmd}: {desc}")
    return "\n".join(lines)


def do_look(state) -> str:
    room = ROOMS[state["room"]]
    items = room.get("items", [])
    targets = room.get("targets", [])
    exits = room.get("exits", {})

    items_str = (
        "Нет предметов."
        if not items
        else "Предметы: " + ", ".join(items)
    )
    targets_str = (
        ""
        if not targets
        else "Цели: " + ", ".join(targets)
    )
    exits_str = (
        "Выходов нет."
        if not exits
        else "Выходы: " + ", ".join(sorted(exits.keys()))
    )

    parts = [room["name"], room["desc"], items_str, targets_str, exits_str]
    return "\n".join([p for p in parts if p]).strip()



def do_map(state) -> str:
    """
    Простая ASCII-карта:
      [Start] —— [Hall] —— [Vault]
    Показываем, где игрок, и открыта ли дверь Hall→Vault.
    """
    here = state["room"]

    # дверь считаем открытой, если либо флаг True, либо выход east уже прописан
    hall_exits = ROOMS["hall"].get("exits", {})
    door_open = bool(state.get("door_open")) or ("east" in hall_exits)

    def mark(room_id: str, title: str) -> str:
        return f"[{title}*]" if here == room_id else f"[{title}]"

    start = mark("start", "Start")
    hall  = mark("hall",  "Hall")
    vault = mark("vault", "Vault")

    door = "OPEN" if door_open else "CLOSED"

    lines = [
        f"{start} —— {hall} —— {vault}",
        f"Door Hall→Vault: {door}",
        f"Ты находишься: {ROOMS[here]['name']}",
    ]
    return "\n".join(lines)


def do_save(state) -> str:
    """Сохраняем минимальное состояние в JSON."""
    # собираем предметы по комнатам
    room_items = {}
    for rid, rdata in ROOMS.items():
        room_items[rid] = list(rdata.get("items", []))

    data = {
        "room": state["room"],
        "inventory": sorted(state.get("inventory", set())),
        "won": bool(state.get("won", False)),
        "door_open": bool(state.get("door_open", False)),
        "rng": int(state.get("rng", 1)),
        "room_items": room_items,
    }

    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        return f"Игра сохранена в {SAVE_FILE}."
    except Exception as e:
        return f"Не удалось сохранить игру: {e}"


def do_load(state) -> str:
    """Загружаем состояние из JSON. Чиним связи, если надо."""
    try:
        with open(SAVE_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return "Файл сохранения не найден."
    except Exception as e:
        return f"Не удалось загрузить игру: {e}"

    # восстановим предметы в комнатах (если они есть в сохранении)
    saved_items = data.get("room_items", {})
    for rid, items in saved_items.items():
        ROOMS.setdefault(rid, {}).setdefault("items", [])
        ROOMS[rid]["items"] = list(items)

    # валидация и раскладывание по state
    state["room"] = data.get("room", START_ROOM_ID)
    inv = data.get("inventory", [])
    state["inventory"] = set(inv) if isinstance(inv, list) else set()
    state["won"] = bool(data.get("won", False))
    state["door_open"] = bool(data.get("door_open", False))
    state["rng"] = int(data.get("rng", 1))

    # режим загадки точно выключаем
    state["awaiting_answer"] = False
    state["expected"] = set()
    state["on_success_msg"] = ""

    # если была открыта дверь — гарантируем выход на восток из hall
    if state["door_open"]:
        hall = ROOMS["hall"]
        hall.setdefault("exits", {})["east"] = "vault"

    return "Сохранение загружено."



def do_go(state, args) -> str:
    if not args:
        return "Куда идти? Использование: go <north|south|east|west> (можно n/s/e/w)"
    direction = DIR_ALIASES.get(args[0].lower(), args[0].lower())
    room = ROOMS[state["room"]]
    exits = room.get("exits", {})
    if direction not in exits:
        return f"В направлении '{direction}' нет выхода."

    next_room = exits[direction]

   #Без ключа — не пускаем
    if next_room == VAULT_ROOM_ID and ITEM_RUSTY_KEY not in state["inventory"]:
        return "Дверь в сокровищницу заперта. Похоже, нужен ключ."

    state["room"] = next_room

    look_msg = do_look(state)   # сохраняем описание новой комнаты

    event_msg = random_event(state)
    if event_msg:
        return look_msg + "\n" + event_msg

    return look_msg


def do_take(state, args) -> str:
    if not args:
        return "Уточни, что взять: take <item>"
    item = args[0]
    room = ROOMS[state["room"]]
    if item not in room.get("items", []):
        return f"Здесь нет предмета '{item}'."
    room["items"].remove(item)
    state["inventory"].add(item)
    return f"Взяла: {item}. {format_inv(state['inventory'])}"


def do_drop(state, args) -> str:
    if not args:
        return "Что бросить? Использование: drop <item>"

    item = args[0]
    inv = state["inventory"]
    if item not in inv:
        return f"У тебя нет '{item}'."

    # удаляем из инвентаря и кладём в текущую комнату
    inv.remove(item)
    room = ROOMS[state["room"]]
    room.setdefault("items", []).append(item)

    return f"Выбросила: {item}. {format_inv(state['inventory'])}"


def do_examine(state, args) -> str:
    if not args:
        return "Кого осмотреть? Использование: examine <thing>"
    thing = args[0]
    room = ROOMS[state["room"]]
    visible = set(room.get("items", [])) | set(room.get("targets", []))
    if thing not in visible and thing not in state["inventory"]:
        return f"Ты не видишь здесь '{thing}'."
    return DESCRIPTIONS.get(thing, f"Ничего особенного про '{thing}'.")


def do_use(state, args) -> str:
    """
    Синтаксис: use <item> on <target>  ИЛИ коротко: use keypad
    Работает только с видимыми целями в текущей комнате.
    """
    room = ROOMS[state["room"]]
    visible_targets = set(room.get("targets", []))

    # Короткая форма для keypad (только если keypad виден здесь)
    if args and args[0] == "keypad":
        if "keypad" not in visible_targets:
            return "Здесь нет клавиатуры."
        state["awaiting_answer"] = True
        state["expected"] = {"10", "десять"}
        state["on_success_msg"] = "Щёлк! Дверь на востоке открылась."
        return (
            "На клавиатуре мигает вопрос: 'Сколько будет 5 + 5?' "
            "Введи ответ числом или словом."
        )

    # Стандартная форма: use <item> on <target>
    if len(args) < 3 or args[1] != "on":
        return "Использование: use <item> on <target> (или use keypad)"

    item, target = args[0], args[2]

    # цель должна быть видна
    if target not in visible_targets:
        return f"Здесь нет цели '{target}'."

    # предмет должен быть у игрока
    if item not in state["inventory"]:
        return f"У тебя нет '{item}'."

    # Победа: ключ на сундук (в комнате сокровищ)
    if item == ITEM_RUSTY_KEY and target == TARGET_TREASURE_CHEST:
        state["won"] = True
        return WIN_MESSAGE

    return f"Не выходит использовать {item} на {target}."



def attempt_open_treasure(state) -> str:
    """Пробуем открыть сундук в сокровищнице."""
    # можно открыть только, находясь в комнате сокровищ
    if state["room"] != VAULT_ROOM_ID:
        return "Здесь нет сокровищницы."

    # без ключа — мимо
    if ITEM_RUSTY_KEY not in state["inventory"]:
        return "Замок не поддаётся. Похоже, нужен ключ."

    # победа
    state["won"] = True
    return WIN_MESSAGE


def do_open(state, args) -> str:
    if not args:
        return "Что открыть? Использование: open <target>"
    target = args[0]

    # поддержим синонимы
    if target in {TARGET_TREASURE_CHEST, "chest", "treasure", "treasure_chest"}:
        return attempt_open_treasure(state)

    return f"Не знаю, как открыть '{target}'."



def handle_answer(state, user_text: str) -> str:
    """Проверка ответа на загадку (клавиатура в коридоре)."""
    # НОРМАЛИЗУЕМ ответ
    answer = user_text.strip().lower().strip(" .,!?:;")

    # Если уже не ждём ответ — не перехватываем ввод
    if not state.get("awaiting_answer"):
        return "Сейчас ничего не спрашивают."

    # Разрешённые варианты
    ok = {"10", "десять"}

    if answer in ok:
        # выходим из режима загадки
        state["awaiting_answer"] = False
        state["expected"] = set()

        # открываем восточный выход из коридора
        hall = ROOMS["hall"]
        hall.setdefault("exits", {})["east"] = "vault"

        # ← НОВОЕ: фиксируем это в состоянии (для карты/сохранений)
        state["door_open"] = True

        msg = state.get("on_success_msg", "")
        state["on_success_msg"] = ""
        return msg or "Верный ответ. Можно двигаться дальше."
    else:
        return "Неверно. Попробуй ещё раз."


def handle_input(state, user_input: str):
    """Вернёт (сообщение, продолжать_ли_игру)."""
    cmd, args = split_command(user_input)

    # если ждём ответ на загадку — любая строка считается ответом
    if state.get("awaiting_answer"):
        return (handle_answer(state, user_input), True)

    if not cmd:
        return ("", True)

    if cmd == "help":
        return (do_help(), True)
    if cmd == "look":
        return (do_look(state), True)
    if cmd == "map":
        return (do_map(state), True)
    if cmd == "save":
        return (do_save(state), True)
    if cmd == "load":
        return (do_load(state), True)
    if cmd == "inv":
        return (format_inv(state["inventory"]), True)
    if cmd == "examine":
        return (do_examine(state, args), True)
    if cmd == "take":
        return (do_take(state, args), True)
    if cmd == "drop":
        return (do_drop(state, args), True)
    if cmd == "open":
        return (do_open(state, args), not state.get("won", False))
    if cmd == "go":
        return (do_go(state, args), True)
    if cmd == "use":
        msg = do_use(state, args)
    if state["won"]:
        return (msg, False)
        return (msg, True)
    if cmd == "quit":
        return ("Выход из игры. Пока!", False)

    return ("Неизвестная команда. Набери 'help'.", True)
