"""Ventana principal — integra todos los widgets y el worker."""

import os
from typing import List, Optional

from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QMainWindow,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from src.config.settings import AppConfig
from src.service.optimizer import OptimizationResult
from src.service.scanner import ImageFile, ImageScanner
from src.ui.widgets.file_list import FileListWidget
from src.ui.widgets.folder_picker import FolderPickerWidget
from src.ui.widgets.progress_panel import ProgressPanel
from src.ui.widgets.settings_panel import SettingsPanel
from src.worker.optimizer_worker import OptimizerWorker


class MainWindow(QMainWindow):
    """Ventana principal de Image Optimizer."""

    def __init__(self):
        super().__init__()
        self._worker: Optional[OptimizerWorker] = None
        self._image_files: List[ImageFile] = []
        self._setup_ui()
        self._wire_signals()

    def _setup_ui(self):
        self.setWindowTitle(f"{AppConfig.APP_NAME} v{AppConfig.APP_VERSION}")
        self.setMinimumSize(AppConfig.MIN_WIDTH, AppConfig.MIN_HEIGHT)

        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setSpacing(8)
        layout.setContentsMargins(12, 12, 12, 12)

        self._folder_picker = FolderPickerWidget()
        layout.addWidget(self._folder_picker)

        self._settings_panel = SettingsPanel()
        layout.addWidget(self._settings_panel)

        self._file_list = FileListWidget()
        layout.addWidget(self._file_list, stretch=1)

        self._progress_panel = ProgressPanel()
        layout.addWidget(self._progress_panel)

    def _wire_signals(self):
        self._folder_picker.folders_changed.connect(self._on_folders_changed)
        self._progress_panel.start_clicked.connect(self._on_start)
        self._progress_panel.cancel_clicked.connect(self._on_cancel)

    @Slot(str, str)
    def _on_folders_changed(self, source: str, dest: str):
        """Al cambiar las carpetas, escanear y mostrar archivos."""
        self._progress_panel.reset()
        self._file_list.clear()
        try:
            scanner = ImageScanner()
            self._image_files = scanner.scan(source)
            self._file_list.load_files(self._image_files)
            self._progress_panel.log(f"Found {len(self._image_files)} images in {source}")
        except Exception as e:
            self._progress_panel.log(f"Error scanning folder: {e}")
            self._image_files = []

    @Slot()
    def _on_start(self):
        """Inicia el procesamiento del batch."""
        if not self._image_files:
            QMessageBox.warning(self, "No files", "No images found. Select a source folder first.")
            return
        dest = self._folder_picker.dest_folder
        if not dest:
            QMessageBox.warning(self, "No output", "Please select an output folder.")
            return

        config = self._settings_panel.get_config(dest)
        self._progress_panel.reset()
        self._progress_panel.set_running(True)
        self._progress_panel.log(f"Starting optimization of {len(self._image_files)} files...")

        # Crear nuevo worker (QThread no se puede reutilizar)
        self._worker = OptimizerWorker(image_files=self._image_files, config=config)
        self._worker.progress.connect(self._on_progress)
        self._worker.file_completed.connect(self._on_file_completed)
        self._worker.batch_completed.connect(self._on_batch_completed)
        self._worker.error.connect(self._on_error)
        self._worker.finished.connect(lambda: self._progress_panel.set_running(False))
        self._worker.start()

    @Slot()
    def _on_cancel(self):
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            self._progress_panel.log("Cancelling...")

    @Slot(int, int)
    def _on_progress(self, current: int, total: int):
        self._progress_panel.set_progress(current, total)

    @Slot(str, object)
    def _on_file_completed(self, path: str, result):
        filename = os.path.basename(path)
        if result.success:
            self._progress_panel.log(
                f"✓ {filename} — {result.savings_percent:.1f}% smaller"
            )
        else:
            self._progress_panel.log(f"✗ {filename} — Error: {result.error}")
        self._file_list.update_file_result(path, result)

    @Slot(list)
    def _on_batch_completed(self, results: List[OptimizationResult]):
        successful = sum(1 for r in results if r.success)
        total_saved = sum(r.savings_bytes for r in results if r.success)
        self._progress_panel.show_summary(len(results), successful, total_saved)

    @Slot(str)
    def _on_error(self, message: str):
        self._progress_panel.log(f"CRITICAL ERROR: {message}")
        QMessageBox.critical(self, "Error", message)

    def closeEvent(self, event):
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            self._worker.wait(3000)
        event.accept()
