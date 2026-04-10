"""Panel de configuración: calidad, resize, metadata."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QButtonGroup,
    QCheckBox,
    QDoubleSpinBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QRadioButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

from src.config.settings import AppConfig
from src.service.optimizer import OptimizeConfig


class SettingsPanel(QWidget):
    """Panel de configuración de optimización."""

    settings_changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        group = QGroupBox("Settings")
        group_layout = QVBoxLayout(group)

        # ── Quality Slider ──────────────────────────────────────────────────
        quality_row = QHBoxLayout()
        quality_row.addWidget(QLabel("Quality:"))
        self._quality_slider = QSlider(Qt.Orientation.Horizontal)
        self._quality_slider.setMinimum(AppConfig.MIN_QUALITY)
        self._quality_slider.setMaximum(AppConfig.MAX_QUALITY)
        self._quality_slider.setValue(AppConfig.DEFAULT_QUALITY)
        self._quality_slider.setTickInterval(10)
        quality_row.addWidget(self._quality_slider)
        self._quality_label = QLabel(f"{AppConfig.DEFAULT_QUALITY}")
        self._quality_label.setMinimumWidth(30)
        quality_row.addWidget(self._quality_label)
        self._quality_slider.valueChanged.connect(
            lambda v: self._quality_label.setText(str(v))
        )
        self._quality_slider.valueChanged.connect(lambda _: self.settings_changed.emit())
        group_layout.addLayout(quality_row)

        # ── Strip Metadata ──────────────────────────────────────────────────
        self._strip_meta_cb = QCheckBox("Remove metadata (EXIF)")
        self._strip_meta_cb.setChecked(True)
        self._strip_meta_cb.toggled.connect(lambda _: self.settings_changed.emit())
        group_layout.addWidget(self._strip_meta_cb)

        # ── Resize ──────────────────────────────────────────────────────────
        resize_group = QGroupBox("Resize")
        resize_group.setCheckable(True)
        resize_group.setChecked(False)
        resize_layout = QVBoxLayout(resize_group)
        self._resize_group = resize_group
        self._resize_group.toggled.connect(lambda _: self.settings_changed.emit())

        mode_row = QHBoxLayout()
        self._radio_percent = QRadioButton("By percent:")
        self._radio_percent.setChecked(True)
        self._radio_max_width = QRadioButton("Max width (px):")
        btn_group = QButtonGroup(self)
        btn_group.addButton(self._radio_percent)
        btn_group.addButton(self._radio_max_width)
        mode_row.addWidget(self._radio_percent)
        self._percent_spin = QDoubleSpinBox()
        self._percent_spin.setRange(1.0, 100.0)
        self._percent_spin.setValue(AppConfig.DEFAULT_RESIZE_PERCENT)
        self._percent_spin.setSuffix("%")
        mode_row.addWidget(self._percent_spin)
        mode_row.addWidget(self._radio_max_width)
        self._max_width_spin = QSpinBox()
        self._max_width_spin.setRange(1, 99999)
        self._max_width_spin.setValue(AppConfig.DEFAULT_MAX_WIDTH)
        self._max_width_spin.setSuffix(" px")
        mode_row.addWidget(self._max_width_spin)
        resize_layout.addLayout(mode_row)

        self._radio_percent.toggled.connect(lambda _: self.settings_changed.emit())
        self._percent_spin.valueChanged.connect(lambda _: self.settings_changed.emit())
        self._max_width_spin.valueChanged.connect(lambda _: self.settings_changed.emit())

        group_layout.addWidget(resize_group)
        layout.addWidget(group)

    def get_config(self, output_dir: str) -> OptimizeConfig:
        """Construye un OptimizeConfig con los valores actuales del panel."""
        resize_enabled = self._resize_group.isChecked()
        if self._radio_percent.isChecked():
            resize_mode = "percent"
            resize_value = self._percent_spin.value()
        else:
            resize_mode = "max_width"
            resize_value = float(self._max_width_spin.value())

        return OptimizeConfig(
            output_dir=output_dir,
            quality=self._quality_slider.value(),
            resize_enabled=resize_enabled,
            resize_mode=resize_mode,
            resize_value=resize_value,
            strip_metadata=self._strip_meta_cb.isChecked(),
        )
