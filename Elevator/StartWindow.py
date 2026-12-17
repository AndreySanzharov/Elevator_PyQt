from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QSpinBox, QPushButton

from Elevator.Constants import DEFAULT_FLOORS, MIN_FLOORS, MAX_FLOORS

# Окно с полем для ввода
class StartWindow(QDialog):
    floors: int

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Этажность дома")
        self.setFixedSize(300, 130)

        self.floors = DEFAULT_FLOORS
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Введите количество этажей: "))

        self.spin = QSpinBox()
        self.spin.setRange(MIN_FLOORS, MAX_FLOORS)
        self.spin.setValue(DEFAULT_FLOORS)
        layout.addWidget(self.spin)

        start_button = QPushButton("Запустить эмулятор")
        start_button.clicked.connect(self.accept)
        layout.addWidget(start_button)

    def get_floors(self) -> int:
        return self.spin.value()

    def is_confirmed(self) -> bool:
        return self.result() == QDialog.DialogCode.Accepted