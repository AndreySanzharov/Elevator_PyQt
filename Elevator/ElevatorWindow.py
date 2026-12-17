from PyQt6.QtCore import QTimer, Qt
from PyQt6.QtWidgets import (
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QGroupBox,
    QPushButton,
    QGridLayout,
    QLabel,
    QHBoxLayout,
)

from Elevator.ElevatorModel import ElevatorModel
from Elevator.Constants import TIMER_INTERVAL_SECONDS


class ElevatorWindow(QMainWindow):

    def __init__(self, floor_count: int):
        super().__init__()

        self.floor_count = floor_count

        # Создаём модель лифта
        self.elevator = ElevatorModel(floors=floor_count)

        self.setWindowTitle("Симулятор лифта")
        self.setMinimumSize(600, 500)

        # Создаём интерфейс
        self._init_ui()

        # Настраиваем таймер симуляции
        self.timer = QTimer(self)
        self.timer.setInterval(TIMER_INTERVAL_SECONDS * 1000)
        self.timer.timeout.connect(self._on_timer_tick)
        self.timer.start()

        self._refresh_view()

    # создаем интерфейс
    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)

        # Левая панель: вызов лифта с этажей
        left_panel = self._create_hall_panel()
        main_layout.addWidget(left_panel, stretch=1)

        # Правая панель: состояние лифта и кабина
        right_panel = QWidget()
        right_layout = QVBoxLayout(right_panel)

        status_section = self._create_status_section()
        right_layout.addWidget(status_section)

        cabin_panel = self._create_cabin_panel()
        right_layout.addWidget(cabin_panel)

        main_layout.addWidget(right_panel, stretch=2)

    # статусы лифта
    def _create_status_section(self) -> QWidget:
        status_widget = QWidget()
        status_layout = QVBoxLayout(status_widget)

        # Текущий этаж и направление
        self.state_label = QLabel()
        self.state_label.setStyleSheet(
            "font-size: 18px; font-weight: bold; padding: 15px;"
            "background: #e9eef5; border-radius: 6px;"
        )
        self.state_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_layout.addWidget(self.state_label)

        # Состояние дверей
        self.door_label = QLabel()
        self.door_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_layout.addWidget(self.door_label)

        # Вызовы с этажей
        self.hall_requests_label = QLabel()
        self.hall_requests_label.setWordWrap(True)
        self.hall_requests_label.setStyleSheet(
            "font-size: 12px; padding: 5px;"
        )
        status_layout.addWidget(self.hall_requests_label)

        # Выбранные этажи внутри кабины
        self.cabin_requests_label = QLabel()
        self.cabin_requests_label.setWordWrap(True)
        self.cabin_requests_label.setStyleSheet(
            "font-size: 12px; padding: 5px;"
        )
        status_layout.addWidget(self.cabin_requests_label)
        return status_widget


    # панель вызова лифта с этажей
    def _create_hall_panel(self) -> QWidget:
        group = QGroupBox("Вызов с этажа")
        layout = QVBoxLayout(group)
        for floor in range(self.floor_count, 0, -1):
            button = QPushButton(f"Этаж {floor}")
            button.setMinimumHeight(35)
            button.clicked.connect(
                lambda checked=False, f=floor:
                self._on_hall_button_clicked(f)
            )
            layout.addWidget(button)
        layout.addStretch()

        return group

    # панель выбора этажа внутри кабины
    def _create_cabin_panel(self) -> QWidget:
        group = QGroupBox("Панель кабины")
        layout = QGridLayout(group)
        row, col = 0, 0

        for floor in range(self.floor_count, 0, -1):
            button = QPushButton(str(floor))
            button.setMinimumSize(50, 50)

            button.clicked.connect(
                lambda checked=False, f=floor:
                self._on_cabin_button_clicked(f)
            )

            layout.addWidget(button, row, col)

            col += 1
            if col >= 3:
                col = 0
                row += 1

        return group

    # обработка вызова лифта с этажа
    def _on_hall_button_clicked(self, floor: int):
        self.elevator.add_hall_request(floor)
        print(f"Вызов лифта с этажа {floor}")
        self._refresh_view()

    # Обработка выбора этажа внутри кабины
    def _on_cabin_button_clicked(self, floor: int):
        self.elevator.add_cabin_request(floor)
        print(f"Выбран этаж {floor} в кабине")
        self._refresh_view()

    def _on_timer_tick(self):
        self.elevator.tick()
        self._refresh_view()

    def _update_door_status(self):
        if self.elevator.doors_open:
            self.door_label.setText(
                f"Двери открыты. Закроются через "
                f"{self.elevator.door_ticks_left} сек."
            )

            self.door_label.setStyleSheet(
                "font-size: 14px; color: #16803c; "
                "font-weight: bold; padding: 10px;"
            )

        else:
            self.door_label.setText("Двери закрыты")

            self.door_label.setStyleSheet(
                "font-size: 14px; color: #555; padding: 10px;"
            )

    def _update_requests_status(self):
        # Вызовы с этажей
        if self.elevator.hall_requests:
            pending = ", ".join(str(floor) for floor in self.elevator.hall_requests)
        else:
            pending = "нет"

        self.hall_requests_label.setText(f"Вызовы с этажей: {pending}")

        # Выбор этажей внутри кабины
        if self.elevator.cabin_requests:
            pending = ", ".join(str(floor)for floor in sorted(self.elevator.cabin_requests))
        else:
            pending = "нет"

        self.cabin_requests_label.setText(
            f"Выбрано в кабине: {pending}"
        )

    def _refresh_view(self):
        lift = self.elevator
        self.state_label.setText(
            f"Этаж: {lift.current_floor} из {lift.floors}\n"
            f"Направление: {lift.direction.value}"
        )
        self._update_door_status()
        self._update_requests_status()