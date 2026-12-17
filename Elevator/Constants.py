from enum import Enum


class Direction(Enum):
    STOPPED = "Остановка"
    UP = "Вверх"
    DOWN = "Вниз"


# Параметры по умолчанию
MIN_FLOORS = 2
MAX_FLOORS = 10
DEFAULT_FLOORS = 5
START_FLOOR = 1 # Этаж, на котором стартует лифт
DOOR_OPEN_TIME = 3 # Сколько секунд двери остаются открытыми
TIMER_INTERVAL_SECONDS = 1 # Интервал между этажами (в секундах)