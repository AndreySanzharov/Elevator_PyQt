import sys

from PyQt6.QtWidgets import QApplication

from Elevator.StartWindow import StartWindow
from Elevator.ElevatorWindow import ElevatorWindow

def main():
    app = QApplication(sys.argv)

    dialog = StartWindow()
    dialog.exec()

    if dialog.is_confirmed():
        floor_count = dialog.get_floors()
        print("Введено этажей: ", floor_count)

        window = ElevatorWindow(floor_count)
        window.show()
        sys.exit(app.exec())
    else:
        print("Выход из стартового окна")
        app.quit()


if __name__ == "__main__":
    main()