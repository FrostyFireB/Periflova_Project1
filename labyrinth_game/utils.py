"""Вспомогательные функции для игры.

Публичные функции модуля:
- show_help(commands)
- describe_current_room(game_state)
- pseudo_random(seed, modulo)
- solve_puzzle(game_state)
- attempt_open_treasure(game_state)
- trigger_trap(game_state)
- random_event(game_state)
"""

import math

from labyrinth_game.constants import (
    EVENT_PROBABILITY_MOD,
    RANDOM_EVENT_ROLL_MOD,
    ROOMS,
    TRAP_DANGER_MOD,
    TRAP_FATAL_THRESHOLD,
)


def show_help(commands):
    """Показать список доступных команд.

    Args:
        commands (dict[str, str]): Словарь вида "шаблон команды -> описание".

    Side effects:
        Печатает команды в stdout.
    """
    print("\nДоступные команды:")
    for cmd, desc in commands.items():
        print(f"  {cmd:<16} - {desc}")


def describe_current_room(game_state):
    """Вывести описание текущей комнаты, предметы и выходы.

    Args:
        game_state (dict): Состояние игры с ключом "current_room".

    Side effects:
        Печатает сведения о комнате.
    """
    room_name = game_state['current_room']
    room = ROOMS[room_name]
    print(f"== {room_name.upper()} ==")
    print(room['description'])
    if room['items']:
        print("Заметные предметы:", ", ".join(room['items']))
    print("Выходы:", ", ".join(room['exits'].keys()))
    if room['puzzle']:
        print("Кажется, здесь есть загадка (используйте команду solve).")


def pseudo_random(seed: int, modulo: int) -> int:
    """Детерминированный псевдослучайный генератор на основе синуса.

    Args:
        seed (int): Начальное семя генератора.
        modulo (int): Верхняя граница диапазона (исключительно).

    Returns:
        int: Целое число в диапазоне [0, modulo).
    """
    if modulo <= 0:
        return 0
    x = math.sin(seed * 12.9898) * 43758.5453
    frac = x - math.floor(x)
    return int(frac * modulo)


def _norm(name: str) -> str:
    """Нормализуем имена предметов: нижний регистр, подчёркивания→пробелы."""
    return name.replace("_", " ").strip().lower()


def solve_puzzle(game_state):
    """Решить загадку в текущей комнате (если она есть).

    Args:
        game_state (dict): Состояние игры.

    Side effects:
        Печатает подсказки и результат, снимает загадку у комнаты,
        может выдать награду (ключ) в инвентарь, активировать ловушку.
    """
    room_name = game_state['current_room']
    room = ROOMS[room_name]
    puzzle = room.get('puzzle')
    if not puzzle:
        print("Загадок здесь нет.")
        return

    question, answer = puzzle
    print(question)
    from labyrinth_game.player_actions import get_input

    user = get_input("Ваш ответ: ")

    # Поддержка альтернативных ответов: '10' и 'десять', и т.п.
    def _answers_equal(user_ans: str, true_ans) -> bool:
        ua = user_ans.strip().lower()
        # поддержим варианты: число-строка и её словесная форма для 10
        valid = {str(true_ans).strip().lower()}
        word_map = {"10": {"10", "десять"}}
        valid |= word_map.get(str(true_ans).strip(), set())
        return ua in valid

    if _answers_equal(user, answer):
        print("Верно! Загадка разгадана.")
        room['puzzle'] = None  # нельзя решать повторно

        # Награда зависит от комнаты
        reward_by_room = {
            'hall': 'treasure_key',
            'library': 'rusty_key',
        }
        reward = reward_by_room.get(room_name)
        if reward:
            inv = game_state['player_inventory']
            if _norm(reward) not in {_norm(i) for i in inv}:
                inv.append(reward.replace('_', ' '))
                print(f"Вы получаете награду: {reward.replace('_', ' ')}")
    else:
        print("Неверно. Попробуйте снова.")
        if room_name == 'trap_room':
            # Ошибка в ловушечной комнате может активировать ловушку
            trigger_trap(game_state)


def attempt_open_treasure(game_state):
    """Попытаться открыть сундук в сокровищнице (ключом или кодом).

    Args:
        game_state (dict): Состояние игры.

    Side effects:
        Печатает результат, может открыть сундук и завершить игру (победа),
        модифицирует предметы в комнате.
    """
    room_name = game_state['current_room']
    room = ROOMS[room_name]
    items = room.get('items', [])

    # Проверим наличие сундука (учитываем варианты имени)
    chest_names = {"treasure chest", "treasure_chest"}
    has_chest = any(_norm(it) in {_norm(n) for n in chest_names} for it in items)
    if not has_chest:
        print("Сундук уже открыт или отсутствует.")
        return

    inv = game_state['player_inventory']
    key_names = {"treasure key", "treasure_key", "rusty key", "rusty_key"}
    has_key = any(_norm(k) in {_norm(n) for n in key_names} for k in inv)

    if has_key:
        print("Вы применяете ключ, и замок щёлкает. Сундук открыт!")
        # Удаляем сундук из предметов комнаты
        room['items'] = [
            it for it in items if _norm(it) not in {_norm(n) for n in chest_names}
        ]
        print("В сундуке сокровище! Вы победили!")
        game_state['game_over'] = True
        return

    # Предложить ввести код
    from labyrinth_game.player_actions import get_input

    print(
        "Сундук заперт. У вас нет подходящего ключа. Ввести код? (да/нет)"
    )
    choice = get_input().lower()
    if choice == "да":
        code = get_input("Код: ")
        puzzle = room.get('puzzle')
        correct = str(puzzle[1]).strip() if puzzle else None
        if correct and code.strip() == correct:
            print("Код принят. Сундук открыт!")
            room['items'] = [
                it for it in items if _norm(it) not in {_norm(n) for n in chest_names}
            ]
            print("В сундуке сокровище! Вы победили!")
            game_state['game_over'] = True
        else:
            print("Неверный код.")
    else:
        print("Вы отступаете от сундука.")


def trigger_trap(game_state):
    """Смоделировать срабатывание ловушки с негативными последствиями.

    Args:
        game_state (dict): Состояние игры.

    Side effects:
        Печатает события, может отобрать предмет из инвентаря или
        завершить игру поражением.
    """
    print("Ловушка активирована! Пол стал дрожать...")
    inv = game_state.get('player_inventory', [])
    if inv:
        idx = pseudo_random(game_state.get('steps_taken', 0), len(inv))
        lost = inv.pop(idx)
        print(f"Вы потеряли предмет: {lost}")
        return

    # Инвентарь пуст — шанс поражения
    danger = pseudo_random(game_state.get('steps_taken', 0), TRAP_DANGER_MOD)
    if danger < TRAP_FATAL_THRESHOLD:
        print("Вы оступились и упали в яму. Поражение.")
        game_state['game_over'] = True
    else:
        print("Вы чудом уцелели и выбрались.")


def random_event(game_state):
    """Случайные события при перемещении между комнатами.

    Args:
        game_state (dict): Состояние игры.

    Side effects:
        Печатает событие, может изменить инвентарь/комнату или запустить ловушку.
    """
    # Низкая вероятность события
    if pseudo_random(game_state.get('steps_taken', 0), EVENT_PROBABILITY_MOD) != 0:
        return

    roll = pseudo_random(game_state.get('steps_taken', 0) + 1, RANDOM_EVENT_ROLL_MOD)
    room = ROOMS[game_state['current_room']]
    inv = game_state['player_inventory']

    if roll == 0:
        print("Вы находите на полу монетку.")
        room['items'].append('coin')
    elif roll == 1:
        print("Вы слышите шорох в темноте...")
        if any(i.lower() == 'sword' for i in inv):
            print("Вы демонстрируете меч — существо отступает.")
    else:
        in_trap = game_state['current_room'] == 'trap_room'
        has_torch = any(i.lower() == 'torch' for i in inv)
        if in_trap and not has_torch:
            print("Опасно в темноте — может сработать ловушка!")
            trigger_trap(game_state)
