"""Widget para selección de carpeta origen y destino."""

import os

from PySide6.QtCore import QSettings, Signal
from PySide6.QtWidgets import (
    QFileDialog,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)


class FolderPickerWidget(QWidget):
    """Permite al usuario seleccionar carpetas de entrada y salida."""

    folders_changed = Signal(str, str)  # (source_folder, dest_folder)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._source = ""
        self._dest = ""
        self._setup_ui()
        self._settings = QSettings("optimizer-images", "ImageOptimizer")
        saved_src = self._settings.value("last_source", "")
        saved_dst = self._settings.value("last_dest", "")
        if saved_src and os.path.isdir(saved_src):
            self._source = saved_src
            self._src_input.setText(saved_src)
        if saved_dst and os.path.isdir(saved_dst):
            self._dest = saved_dst
            self._dst_input.setText(saved_dst)

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        group = QGroupBox("Folders")
        group_layout = QVBoxLayout(group)

        # Source folder row
        src_row = QHBoxLayout()
        src_row.addWidget(QLabel("Source:"))
        self._src_input = QLineEdit()
        self._src_input.setPlaceholderText("Select source folder...")
        self._src_input.setReadOnly(True)
        src_row.addWidget(self._src_input)
        src_btn = QPushButton("Browse…")
        src_btn.clicked.connect(self._pick_source)
        src_row.addWidget(src_btn)
        group_layout.addLayout(src_row)

        # Destination folder row
        dst_row = QHBoxLayout()
        dst_row.addWidget(QLabel("Output:"))
        self._dst_input = QLineEdit()
        self._dst_input.setPlaceholderText("Select destination folder...")
        self._dst_input.setReadOnly(True)
        dst_row.addWidget(self._dst_input)
        dst_btn = QPushButton("Browse…")
        dst_btn.clicked.connect(self._pick_dest)
        dst_row.addWidget(dst_btn)
        group_layout.addLayout(dst_row)

        layout.addWidget(group)

    def _pick_source(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Source Folder", self._source or "")
        if folder:
            self._source = folder
            self._src_input.setText(folder)
            self._settings.setValue("last_source", folder)
            self._emit_if_ready()

    def _pick_dest(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Output Folder", self._dest or "")
        if folder:
            self._dest = folder
            self._dst_input.setText(folder)
            self._settings.setValue("last_dest", folder)
            self._emit_if_ready()

    def _emit_if_ready(self):
        if self._source and self._dest:
            self.folders_changed.emit(self._source, self._dest)

    @property
    def source_folder(self) -> str:
        return self._source

    @property
    def dest_folder(self) -> str:
        return self._dest
