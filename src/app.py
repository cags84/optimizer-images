import sys
from PySide6.QtWidgets import QApplication
from src.ui.main_window import MainWindow


def run():
    app = QApplication(sys.argv)
    app.setApplicationName("Image Optimizer")
    app.setOrganizationName("optimizer-images")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
