"""Действия игрока: инвентарь, ввод, перемещение, взаимодействие с предметами.

Публичные функции модуля:
- show_inventory(game_state)
- get_input(prompt)
- move_player(game_state, direction)
- take_item(game_state, item_name)
- use_item(game_state, item_name)
"""

from labyrinth_game.constants import ROOMS


def show_inventory(game_state):
    """Вывести содержимое инвентаря игрока.

    Args:
        game_state (dict): Текущее состояние игры с ключом
            "player_inventory" — список предметов.

    Side effects:
        Печатает содержимое инвентаря в stdout.
    """
    inventory = game_state.get('player_inventory', [])
    if inventory:
        print("Ваш инвентарь:", ", ".join(inventory))
    else:
        print("Инвентарь пуст.")

def get_input(prompt="> "):
    """Безопасное чтение пользовательского ввода.

    Args:
        prompt (str): Приглашение ко вводу.

    Returns:
        str: Строка без пробелов по краям. В случае Ctrl+C/D вернёт "quit".
    """
    try:
        return input(prompt).strip()
    except (KeyboardInterrupt, EOFError):
        print("\nВыход из игры.")
        return "quit"


def move_player(game_state, direction: str):
    """Переместить игрока в указанном направлении.

    Проверяет валидность направления и наличие выхода из текущей комнаты.
    В случае перехода в сокровищницу требует наличия подходящего ключа.

    Args:
        game_state (dict): Текущее состояние игры.
        direction (str): Направление (north/south/east/west).

    Side effects:
        Обновляет "current_room", "steps_taken", печатает описание
        комнаты и может запускать случайные события.
    """
    if not direction:
        print("Уточните направление: go <north|south|east|west>.")
        return

    current = game_state['current_room']
    exits = ROOMS[current]['exits']
    next_room = exits.get(direction.lower())
    if next_room:
        # Если пытаемся войти в treasure_room — проверим наличие ключа
        if next_room == 'treasure_room':
            inv = game_state.get('player_inventory', [])
            def _norm_key_name(s: str) -> str:
                return s.replace('_', ' ').strip().lower()
            keys = {_norm_key_name('treasure_key'), _norm_key_name('rusty_key')}
            inv_norm = {_norm_key_name(i) for i in inv}
            if not (inv_norm & keys):
                print("Дверь заперта. Нужен ключ, чтобы пройти дальше.")
                return
            print(
                "Вы используете найденный ключ, чтобы открыть путь в комнату "
                "сокровищ."
            )
        game_state['current_room'] = next_room
        game_state['steps_taken'] += 1
        # Импорт внутри функции, чтобы избежать циклических зависимостей
        from labyrinth_game.utils import describe_current_room

        describe_current_room(game_state)
        from labyrinth_game.utils import random_event
        random_event(game_state)
    else:
        print("Нельзя пойти в этом направлении.")


def _find_item_case_insensitive(items, name: str):
    return next((it for it in items if it.lower() == name.lower()), None)


def take_item(game_state, item_name: str):
    """Подобрать предмет из текущей комнаты в инвентарь.

    Args:
        game_state (dict): Текущее состояние игры.
        item_name (str): Имя предмета.

    Side effects:
        Перемещает найденный предмет из комнаты в инвентарь и печатает
        результат операции.
    """
    if not item_name:
        print("Уточните предмет: take <item>.")
        return

    room = ROOMS[game_state['current_room']]
    found = _find_item_case_insensitive(room['items'], item_name)
    if found:
        room['items'].remove(found)
        game_state['player_inventory'].append(found)
        print(f"Вы подняли: {found}")
    else:
        print("Такого предмета здесь нет.")


def use_item(game_state, item_name: str):
    """Использовать предмет из инвентаря с простыми эффектами.

    Поддерживаются предметы: torch, sword, bronze box. Для "bronze box"
    возможна выдача ключа "rusty key" при первом использовании.

    Args:
        game_state (dict): Текущее состояние игры.
        item_name (str): Имя предмета из инвентаря.

    Side effects:
        Печатает результат, может модифицировать инвентарь игрока.
    """
    if not item_name:
        print("Уточните предмет: use <item>.")
        return

    inv = game_state['player_inventory']
    owned = _find_item_case_insensitive(inv, item_name)
    if not owned:
        print("У вас нет такого предмета.")
        return

    key_name = "rusty key"  # соответствуем названию из ROOMS

    match owned.lower():
        case "torch":
            print("Вы зажгли факел. Стало светлее.")
        case "sword":
            print("Вы крепче сжали меч. Чувствуете уверенность.")
        case "bronze box":
            if not _find_item_case_insensitive(inv, key_name):
                inv.append(key_name)
                print("Вы открыли бронзовую шкатулку и нашли: rusty key")
            else:
                print("Шкатулка пуста.")
        case _:
            print("Вы не знаете, как использовать этот предмет.")
