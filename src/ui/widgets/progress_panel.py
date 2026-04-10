"""Panel de progreso, logs y botones de acción."""

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QPushButton,
    QSizePolicy,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)


class ProgressPanel(QWidget):
    """Barra de progreso, área de logs, y botones Start/Cancel."""

    start_clicked = Signal()
    cancel_clicked = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        # Progress bar + label
        progress_row = QHBoxLayout()
        self._progress_bar = QProgressBar()
        self._progress_bar.setMinimum(0)
        self._progress_bar.setValue(0)
        progress_row.addWidget(self._progress_bar)
        self._progress_label = QLabel("Ready")
        self._progress_label.setMinimumWidth(160)
        progress_row.addWidget(self._progress_label)
        layout.addLayout(progress_row)

        # Log area
        self._log = QTextEdit()
        self._log.setReadOnly(True)
        self._log.setMaximumHeight(120)
        self._log.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout.addWidget(self._log)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()
        self._start_btn = QPushButton("Start Optimization")
        self._start_btn.setMinimumWidth(160)
        self._start_btn.clicked.connect(self.start_clicked)
        btn_row.addWidget(self._start_btn)
        self._cancel_btn = QPushButton("Cancel")
        self._cancel_btn.setMinimumWidth(100)
        self._cancel_btn.setEnabled(False)
        self._cancel_btn.clicked.connect(self.cancel_clicked)
        btn_row.addWidget(self._cancel_btn)
        layout.addLayout(btn_row)

    def set_progress(self, current: int, total: int) -> None:
        self._progress_bar.setMaximum(total)
        self._progress_bar.setValue(current)
        self._progress_label.setText(f"{current} / {total} files")

    def set_running(self, running: bool) -> None:
        self._start_btn.setEnabled(not running)
        self._cancel_btn.setEnabled(running)

    def log(self, message: str) -> None:
        self._log.append(message)
        self._log.verticalScrollBar().setValue(self._log.verticalScrollBar().maximum())

    def reset(self) -> None:
        self._progress_bar.setValue(0)
        self._progress_label.setText("Ready")
        self._log.clear()

    def show_summary(self, total: int, successful: int, total_saved_bytes: int) -> None:
        saved_kb = total_saved_bytes / 1024
        msg = f"Done! {successful}/{total} files optimized. Saved {saved_kb:.1f} KB total."
        self._progress_label.setText(msg)
        self.log(f"✓ {msg}")
