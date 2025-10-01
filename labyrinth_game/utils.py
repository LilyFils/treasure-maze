from .constants import (
    EVENT_PROBABILITY,
    RNG_A,
    RNG_C,
    RNG_M,
    START_ROOM_ID,
)


def normalize(text: str) -> str:
    """Упрощённая нормализация пользовательского ввода."""
    return " ".join(text.strip().lower().split())

def split_command(user_input: str):
    """
    Разделить ввод на команду и аргументы.
    Пример: 'take rusty_key' -> ('take', ['rusty_key']).
    """
    norm = normalize(user_input)
    if not norm:
        return "", []
    parts = norm.split()
    return parts[0], parts[1:]

def format_inv(inv: set[str]) -> str:
    if not inv:
        return "Инвентарь пуст."
    return "Инвентарь: " + ", ".join(sorted(inv))



def pseudo_random(seed: int, modulo: int) -> tuple[int, int]:
    """Простой LCG. Возвращает (новый_сид, значение % modulo)."""
    new_seed = (RNG_A * seed + RNG_C) % RNG_M
    return new_seed, (new_seed % modulo)

def trigger_trap(state) -> str:
    """
    Ловушка: щёлк — пол уходит из-под ног.
    Простая версия: игрок падает в люк и откатывается в стартовую.
    """
    state["room"] = START_ROOM_ID
    state["awaiting_answer"] = False
    state["expected"] = set()
    state["on_success_msg"] = ""
    return "ЛОВУШКА! Пол щёлкнул, и тебя унесло назад в стартовую комнату."

def random_event(state) -> str:
    """
    Проверяем, случилось ли событие после успешного хода.
    Сид лежит в state['rng'] и всегда обновляется.
    """
    seed = int(state.get("rng", 1))
    seed, roll100 = pseudo_random(seed, 100)
    state["rng"] = seed

    if roll100 < EVENT_PROBABILITY:
        return trigger_trap(state)

    return ""
