import sys
from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QLabel,
    QVBoxLayout,
    QWidget
)
from PySide6.QtCore import Qt, QObject, QThread, Signal
import keyboard
import threading


class KeyboardListener(QObject):
    increment_signal = Signal()
    reset_signal = Signal()
    decrease_signal = Signal()

    def __init__(self, stop_event, parent=None):
        super().__init__(parent)
        self.stop_event = stop_event

    def run(self):
        # keyboard.on_release_key('7', lambda e: self.reset_signal.emit())
        keyboard.on_release_key('7', lambda e: self.decrease_signal.emit())
        keyboard.on_release_key('9', lambda e: self.increment_signal.emit())

        while not self.stop_event.is_set():
            threading.Event().wait(0.1)

        keyboard.unhook_all()


class NumpadCounterApp(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowFlags(self.windowFlags() | Qt.WindowType.WindowStaysOnTopHint)
        self.setWindowTitle("Counter")

        self.counter = 0
        self.stop_event = threading.Event()

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        self.counter_label = QLabel()
        self.counter_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.counter_label.setStyleSheet("font-size: 36px; font-weight: bold;")
        main_layout.addWidget(self.counter_label)

        self.keyboard_thread = QThread()
        self.listener_object = KeyboardListener(self.stop_event)
        self.listener_object.moveToThread(self.keyboard_thread)

        self.listener_object.increment_signal.connect(self.increment_counter)
        self.listener_object.reset_signal.connect(self.reset_counter)
        self.listener_object.decrease_signal.connect(self.decrease_counter)

        self.keyboard_thread.started.connect(self.listener_object.run)

        self.keyboard_thread.start()

        self.update_counter_label()
        QApplication.instance().aboutToQuit.connect(self.stop_thread)

    def increment_counter(self):
        self.counter += 1
        self.update_counter_label()

    def decrease_counter(self):
        self.counter -= 1
        self.update_counter_label()

    def reset_counter(self):
        self.counter = 0
        self.update_counter_label()

    def update_counter_label(self):
        self.counter_label.setText(f"{self.counter}")

    def stop_thread(self):
        self.stop_event.set()
        self.keyboard_thread.quit()
        self.keyboard_thread.wait()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = NumpadCounterApp()
    window.show()
    sys.exit(app.exec())
