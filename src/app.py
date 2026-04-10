import sys
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow

def run():
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("Image Optimizer")
    window.setMinimumSize(900, 600)
    label = QLabel("Image Optimizer — Coming soon", window)
    label.move(50, 50)
    window.show()
    sys.exit(app.exec())
