
# Лабиринт сокровищ

Консольная игра на Python, где игрок блуждает по комнатам, собирает артефакты, решает загадки и охотится за главным призом.

## Установка

```bash
poetry install
# или
make install
```

## Запуск

```bash
poetry run project
# или
make project
```

## Архитектура

- `labyrinth_game/constants.py` — неизменяемые данные и конфигурация игры: карта комнат `ROOMS`, словарь команд `COMMANDS`, константы вероятностей/порогов событий.
- `labyrinth_game/player_actions.py` — действия игрока и работа с инвентарём: ввод (`get_input`), перемещение (`move_player`), подбор (`take_item`), использование (`use_item`), показ инвентаря (`show_inventory`).
- `labyrinth_game/utils.py` — вспомогательная логика мира: описание комнат (`describe_current_room`), решение загадок (`solve_puzzle`), взаимодействие с сундуком (`attempt_open_treasure`), ловушки и случайные события (`trigger_trap`, `random_event`), псевдослучайность (`pseudo_random`), справка (`show_help`).
- `labyrinth_game/main.py` — точка входа и игровой цикл: инициализация состояния, цикл обработки команд, диспетчеризация (`process_command`).