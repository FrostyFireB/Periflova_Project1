#!/usr/bin/env python3

from labyrinth_game.constants import COMMANDS
from labyrinth_game.player_actions import (
    get_input,
    move_player,
    show_inventory,
    take_item,
    use_item,
)
from labyrinth_game.utils import (
    attempt_open_treasure,
    describe_current_room,
    show_help,
    solve_puzzle,
)


def main():
    game_state = {
        'player_inventory': [],
        'current_room': 'entrance',
        'game_over': False,
        'steps_taken': 0
    }
    print("Добро пожаловать в Лабиринт сокровищ!")
    show_help(COMMANDS)
    describe_current_room(game_state)

    while not game_state['game_over']:
        command = get_input()
        process_command(game_state, command)


def process_command(game_state, command: str):
    """Разобрать и выполнить введённую пользователем команду.

    Поддерживаемые действия:
    - help/пустая строка: показать помощь
    - quit/exit: завершить игру
    - look: описание текущей комнаты
    - solve: решить загадку или открыть сундук в сокровищнице
    - inventory: показать инвентарь
    - go <dir> или просто <dir>: перейти (north/south/east/west)
    - take <item>: поднять предмет
    - use <item>: использовать предмет или взаимодействовать с сундуком

    Args:
        game_state (dict): Текущее состояние игры.
        command (str): Необработанная строка команды пользователя.

    Side effects:
        Печатает результаты, изменяет состояние игры (комнаты,
        инвентарь, флаг завершения) и может запускать события.
    """
    parts = command.split(maxsplit=1)
    action = parts[0].lower() if parts else ""
    arg = parts[1] if len(parts) > 1 else ""

    match action:
        case "help":
            show_help(COMMANDS)
        case "":
            show_help(COMMANDS)
        case "quit" | "exit":
            print("Выход из игры. До новых встреч!")
            game_state['game_over'] = True
        case "look":
            describe_current_room(game_state)
        case "solve":
            # Если мы в сокровищнице — сначала попытка открыть сундук
            if game_state['current_room'] == 'treasure_room':
                attempt_open_treasure(game_state)
            else:
                solve_puzzle(game_state)
        case "inventory":
            show_inventory(game_state)
        case "go":
            move_player(game_state, arg)
        case "north" | "south" | "east" | "west":
            move_player(game_state, action)
        case "take":
            take_item(game_state, arg)
        case "use":
            # Специальный случай: попытка взаимодействовать с сундуком
            is_treasure_room = game_state['current_room'] == 'treasure_room'
            arg_norm = arg.replace(" ", "_").lower()
            if is_treasure_room and arg_norm in {"treasure_chest", "treasure", "chest"}:
                attempt_open_treasure(game_state)
            else:
                use_item(game_state, arg)
        case _:
            print(
                "Неизвестная команда. Доступные: look, go, take, use, inventory, quit."
            )

if __name__ == "__main__":
    main()