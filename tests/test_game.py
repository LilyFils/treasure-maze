import importlib


def fresh_modules(monkeypatch, tmp_path):
    """
    Загружаем модули заново, чтобы сбросить глобальные ROOMS/константы.
    Переопределяем SAVE_FILE на временный путь.
    Отключаем случайные события.
    Возвращаем (pa, const, utils).
    """
    import labyrinth_game.constants as const
    import labyrinth_game.player_actions as pa
    import labyrinth_game.utils as utils

    # Полный перезагруз модулей (сначала constants, потом utils, потом pa)
    const = importlib.reload(const)

    # Сохранение в temp-файл
    monkeypatch.setattr(const, "SAVE_FILE", str(tmp_path / "save.json"), raising=False)

    utils = importlib.reload(utils)
    pa = importlib.reload(pa)

    # Глушим случайные события и в utils, и в pa (pa импортирует имя)
    monkeypatch.setattr(utils, "random_event", lambda state: "", raising=False)
    monkeypatch.setattr(pa, "random_event", lambda state: "", raising=False)

    return pa, const, utils


def test_start_state(monkeypatch, tmp_path):
    pa, const, utils = fresh_modules(monkeypatch, tmp_path)
    state = pa.new_game_state()

    assert state["room"] == const.START_ROOM_ID
    assert state["inventory"] == set()
    assert state["won"] is False
    assert state["door_open"] is False


def test_keypad_unlocks_door_and_flag(monkeypatch, tmp_path):
    pa, const, utils = fresh_modules(monkeypatch, tmp_path)
    s = pa.new_game_state()

    # идти из start в hall
    msg, _ = pa.handle_input(s, "go east")
    assert s["room"] == const.HALL_ROOM_ID

    # активируем загадку и отвечаем
    msg, _ = pa.handle_input(s, "use keypad")
    assert s["awaiting_answer"] is True

    msg, _ = pa.handle_input(s, "10")
    # дверь должна появиться и флаг должен быть True
    assert "east" in const.ROOMS[const.HALL_ROOM_ID].get("exits", {})
    assert s["door_open"] is True
    assert s["awaiting_answer"] is False


def test_cannot_enter_vault_without_key(monkeypatch, tmp_path):
    pa, const, utils = fresh_modules(monkeypatch, tmp_path)
    s = pa.new_game_state()

    # В hall
    pa.handle_input(s, "go east")
    # Открываем дверь загадкой
    pa.handle_input(s, "use keypad")
    pa.handle_input(s, "10")

    # Пытаемся войти в vault без ключа
    msg, _ = pa.handle_input(s, "go east")
    assert s["room"] == const.HALL_ROOM_ID
    assert "нужен ключ" in msg.lower()


def test_win_via_open_with_key(monkeypatch, tmp_path):
    pa, const, utils = fresh_modules(monkeypatch, tmp_path)
    s = pa.new_game_state()

    # Берём ключ
    pa.handle_input(s, "take rusty_key")

    # В hall и открываем дверь
    pa.handle_input(s, "go east")
    pa.handle_input(s, "use keypad")
    pa.handle_input(s, "10")

    # В vault
    pa.handle_input(s, "go east")
    assert s["room"] == const.VAULT_ROOM_ID

    # Открываем сундук
    msg, cont = pa.handle_input(s, "open treasure_chest")
    assert s["won"] is True
    assert cont is False
    assert "побед" in msg.lower()


def test_save_load_room_items(monkeypatch, tmp_path):
    pa, const, utils = fresh_modules(monkeypatch, tmp_path)
    s = pa.new_game_state()

    # В стартовой лежит ключ — забрали и выбросили обратно
    pa.handle_input(s, "take rusty_key")
    pa.handle_input(s, "drop rusty_key")

    # Сохранение
    msg, _ = pa.handle_input(s, "save")
    assert "сохранена" in msg.lower()

    # Немного пошумим, чтобы убедиться, что загрузка перезатрёт
    pa.handle_input(s, "take rusty_key")
    assert "rusty_key" in s["inventory"]

    # Загрузка
    msg, _ = pa.handle_input(s, "load")
    assert "загружено" in msg.lower()

    # После загрузки ключ должен лежать в стартовой комнате, инвентарь пуст
    assert s["inventory"] == set()
    assert "rusty_key" in const.ROOMS[const.START_ROOM_ID].get("items", [])
