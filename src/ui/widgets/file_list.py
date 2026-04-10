"""Tabla de archivos con estado de optimización."""

import os
from typing import List

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QHeaderView,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from src.service.optimizer import OptimizationResult
from src.service.scanner import ImageFile


class FileListWidget(QWidget):
    """Muestra la lista de archivos con su estado y resultados."""

    COL_NAME = 0
    COL_FORMAT = 1
    COL_ORIG_SIZE = 2
    COL_NEW_SIZE = 3
    COL_SAVINGS = 4
    COL_STATUS = 5

    STATUS_PENDING = "Pending"
    STATUS_DONE = "Done"
    STATUS_ERROR = "Error"

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self._summary_label = QLabel("No files loaded.")
        layout.addWidget(self._summary_label)

        self._table = QTableWidget()
        self._table.setColumnCount(6)
        self._table.setHorizontalHeaderLabels(
            ["File", "Format", "Original", "Optimized", "Savings", "Status"]
        )
        self._table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self._table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(4, QHeaderView.ResizeMode.ResizeToContents)
        self._table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeMode.ResizeToContents)
        self._table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self._table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self._table.setAlternatingRowColors(True)
        layout.addWidget(self._table)

    def load_files(self, image_files: List[ImageFile]) -> None:
        """Puebla la tabla con los archivos escaneados."""
        self._table.setRowCount(len(image_files))
        for row, img in enumerate(image_files):
            self._set_cell(row, self.COL_NAME, os.path.basename(img.path))
            self._set_cell(row, self.COL_FORMAT, img.format.upper())
            self._set_cell(row, self.COL_ORIG_SIZE, self._fmt_size(img.size_bytes))
            self._set_cell(row, self.COL_NEW_SIZE, "—")
            self._set_cell(row, self.COL_SAVINGS, "—")
            self._set_cell(row, self.COL_STATUS, self.STATUS_PENDING)

        total = len(image_files)
        self._summary_label.setText(f"{total} image{'s' if total != 1 else ''} found.")

    def update_file_result(self, path: str, result: OptimizationResult) -> None:
        """Actualiza la fila correspondiente al archivo procesado."""
        filename = os.path.basename(path)
        for row in range(self._table.rowCount()):
            if self._table.item(row, self.COL_NAME) and \
               self._table.item(row, self.COL_NAME).text() == filename:
                if result.success:
                    self._set_cell(row, self.COL_NEW_SIZE, self._fmt_size(result.output_size_bytes))
                    self._set_cell(row, self.COL_SAVINGS, f"{result.savings_percent:.1f}%")
                    self._set_cell(row, self.COL_STATUS, self.STATUS_DONE)
                else:
                    self._set_cell(row, self.COL_NEW_SIZE, "—")
                    self._set_cell(row, self.COL_SAVINGS, "—")
                    self._set_cell(row, self.COL_STATUS, self.STATUS_ERROR)
                break

    def clear(self) -> None:
        self._table.setRowCount(0)
        self._summary_label.setText("No files loaded.")

    def _set_cell(self, row: int, col: int, text: str) -> None:
        item = QTableWidgetItem(text)
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self._table.setItem(row, col, item)

    @staticmethod
    def _fmt_size(size_bytes: int) -> str:
        if size_bytes < 1024:
            return f"{size_bytes} B"
        if size_bytes < 1024 ** 2:
            return f"{size_bytes / 1024:.1f} KB"
        return f"{size_bytes / (1024 ** 2):.2f} MB"
