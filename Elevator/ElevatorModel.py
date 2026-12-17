
from Elevator.Constants import Direction, DOOR_OPEN_TIME


class ElevatorModel:
    def __init__(self, floors: int):
        self.floors = floors
        self.current_floor = 1
        self.direction = Direction.STOPPED

        # Вызовы с этажей
        self.hall_requests = []

        # Выбор этажей внутри кабины
        self.cabin_requests = []

        # Состояние дверей
        self.doors_open = False
        self.door_ticks_left = 0

    #Добавить вызов лифта с этажа
    def add_hall_request(self, floor: int):
        if not 1 <= floor <= self.floors:
            return

        if floor == self.current_floor:
            if not self.doors_open:
                self._open_doors()
            return

        if floor not in self.hall_requests:
            self.hall_requests.append(floor)

    # Добавляем заявку на этаж из кабины
    def add_cabin_request(self, floor: int):
        if not 1 <= floor <= self.floors:
            return
        if floor == self.current_floor:
            if not self.doors_open:
                self._open_doors()
            return
        if floor not in self.cabin_requests:
            self.cabin_requests.append(floor)

    # проверка наличия заявок
    def _has_requests(self) -> bool:
        return bool(self.hall_requests or self.cabin_requests)

    # наличие заявок выше текущего этажа
    def _has_requests_above(self) -> bool:
        return any(floor > self.current_floor for floor in self.hall_requests + self.cabin_requests)

    # наличие заявок ниже текущего этажа
    def _has_requests_below(self) -> bool:
        return any(floor < self.current_floor for floor in self.hall_requests + self.cabin_requests)

    def _open_doors(self):
        self.hall_requests = [
            floor for floor in self.hall_requests
            if floor != self.current_floor
        ]

        self.cabin_requests = [floor for floor in self.cabin_requests if floor != self.current_floor]

        self.direction = Direction.STOPPED
        self.doors_open = True
        self.door_ticks_left = DOOR_OPEN_TIME

    # Логика выбора направления движения лифта
    def _choose_direction(self):
        # Если заявок нет, лифт останавливается
        if not self._has_requests():
            self.direction = Direction.STOPPED
            return

        # Если на текущем этаже есть заявка, открываем двери
        if (self.current_floor in self.hall_requests
                or self.current_floor in self.cabin_requests):
            self._open_doors()
            return

        # Движение вверх
        if self.direction == Direction.UP:

            # Продолжаем движение вверх, если есть заявки выше
            if self._has_requests_above():
                return

            # Если выше заявок нет, но есть ниже, меняем направление
            if self._has_requests_below():
                self.direction = Direction.DOWN
            else:
                self.direction = Direction.STOPPED

            return

        # Движение вниз
        if self.direction == Direction.DOWN:

            # Продолжаем движение вниз, если есть заявки ниже
            if self._has_requests_below():
                return

            # Если ниже заявок нет, но есть выше, меняем направление
            if self._has_requests_above():
                self.direction = Direction.UP
            else:
                self.direction = Direction.STOPPED

            return

        # Если лифт остановлен, выбираем направление
        if self._has_requests_above():
            self.direction = Direction.UP
        elif self._has_requests_below():
            self.direction = Direction.DOWN

        # Продолжаем движение вниз, если ниже есть заявки
        if self.direction == Direction.DOWN:
            if self._has_requests_below():
                return

            # Если ниже заявок больше нет, меняем направление
            if self._has_requests_above():
                self.direction = Direction.UP
            else:
                self.direction = Direction.STOPPED

            return

        # Если лифт стоит, выбираем направление
        if self._has_requests_above():
            self.direction = Direction.UP
        elif self._has_requests_below():
            self.direction = Direction.DOWN

    # определяем следующий этаж для остановки
    def _get_next_target(self):
        # Движение вверх
        if self.direction == Direction.UP:
            # Приоритет заявок из кабины, которые находятся ниже текущего этажа лифта
            cabin_targets = [
                floor for floor in self.cabin_requests
                if floor > self.current_floor
            ]

            if cabin_targets:
                return min(cabin_targets)

            # Внешние вызовы: первый по порядку нажатия
            for floor in self.hall_requests:
                if floor > self.current_floor:
                    return floor

        # Движение вниз
        elif self.direction == Direction.DOWN:

            # Приоритет заявок из кабины, которые находятся выше текущего этажа лифта
            cabin_targets = [
                floor for floor in self.cabin_requests
                if floor < self.current_floor
            ]

            if cabin_targets:
                return max(cabin_targets)

            # Внешние вызовы: первый по порядку нажатия
            for floor in self.hall_requests:
                if floor < self.current_floor:
                    return floor

        return None

    def tick(self):
        # Обрабатываем время открытия дверей
        if self.doors_open:
            self.door_ticks_left -= 1

            if self.door_ticks_left <= 0:
                self.doors_open = False
                self.door_ticks_left = 0

            return

        # Выбираем направление движения
        self._choose_direction()

        # Если двери открылись, движение пока не выполняется
        if self.doors_open:
            return

        if self.direction == Direction.STOPPED:
            return

        target_floor = self._get_next_target()

        if target_floor is None:
            self.direction = Direction.STOPPED
            return

        # Перемещаем лифт на один этаж
        if self.direction == Direction.UP:
            self.current_floor += 1

        elif self.direction == Direction.DOWN:
            self.current_floor -= 1

        # Проверяем достижение этажа назначения
        if self.current_floor == target_floor:
            self._open_doors()
