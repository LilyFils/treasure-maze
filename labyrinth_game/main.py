from .constants import GAME_TITLE
from .player_actions import do_look, handle_input, new_game_state


def main() -> None:
    """Точка входа игры (используется poetry-скриптом project)."""
    print(GAME_TITLE)
    print("Набери 'help' для списка команд.\n")

    # стартовое состояние
    state = new_game_state()

    # Покажем, что видно в комнате сразу
    first_look = do_look(state)
    if first_look:
        print(first_look)

    # Главный цикл
    running = True
    while running:
        try:
            user_input = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nВыход из игры. Пока!")
            break

        if not user_input:
            # пустой ввод — просто продолжаем спрашивать
            continue

        msg, running = handle_input(state, user_input)
        if msg:
            print(msg)


if __name__ == "__main__":
    main()
