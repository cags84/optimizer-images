"""
Tests básicos de GUI con pytest-qt.
Validan instanciación y comportamiento de widgets sin interacción visual.
"""
import os
import sys
import pytest


class TestFolderPickerWidget:
    def test_instantiates(self, qtbot):
        from src.ui.widgets.folder_picker import FolderPickerWidget
        widget = FolderPickerWidget()
        qtbot.addWidget(widget)
        assert widget is not None

    def test_initial_folders_empty(self, qtbot):
        from src.ui.widgets.folder_picker import FolderPickerWidget
        widget = FolderPickerWidget()
        qtbot.addWidget(widget)
        assert widget.source_folder == ""
        assert widget.dest_folder == ""


class TestSettingsPanel:
    def test_instantiates(self, qtbot):
        from src.ui.widgets.settings_panel import SettingsPanel
        panel = SettingsPanel()
        qtbot.addWidget(panel)
        assert panel is not None

    def test_get_config_returns_config(self, qtbot, tmp_path):
        from src.ui.widgets.settings_panel import SettingsPanel
        from src.service.optimizer import OptimizeConfig
        panel = SettingsPanel()
        qtbot.addWidget(panel)
        config = panel.get_config(str(tmp_path))
        assert isinstance(config, OptimizeConfig)
        assert config.output_dir == str(tmp_path)
        assert 1 <= config.quality <= 100

    def test_default_quality_is_85(self, qtbot, tmp_path):
        from src.ui.widgets.settings_panel import SettingsPanel
        panel = SettingsPanel()
        qtbot.addWidget(panel)
        config = panel.get_config(str(tmp_path))
        assert config.quality == 85

    def test_resize_disabled_by_default(self, qtbot, tmp_path):
        from src.ui.widgets.settings_panel import SettingsPanel
        panel = SettingsPanel()
        qtbot.addWidget(panel)
        config = panel.get_config(str(tmp_path))
        assert config.resize_enabled is False


class TestFileListWidget:
    def test_instantiates(self, qtbot):
        from src.ui.widgets.file_list import FileListWidget
        widget = FileListWidget()
        qtbot.addWidget(widget)
        assert widget is not None

    def test_load_files_populates_table(self, qtbot):
        from src.ui.widgets.file_list import FileListWidget
        from src.service.scanner import ImageFile
        widget = FileListWidget()
        qtbot.addWidget(widget)
        files = [
            ImageFile(path="/tmp/img1.jpg", size_bytes=100000, format="jpg"),
            ImageFile(path="/tmp/img2.png", size_bytes=50000, format="png"),
        ]
        widget.load_files(files)
        assert widget._table.rowCount() == 2

    def test_clear_empties_table(self, qtbot):
        from src.ui.widgets.file_list import FileListWidget
        from src.service.scanner import ImageFile
        widget = FileListWidget()
        qtbot.addWidget(widget)
        widget.load_files([ImageFile(path="/tmp/img.jpg", size_bytes=1000, format="jpg")])
        widget.clear()
        assert widget._table.rowCount() == 0


class TestProgressPanel:
    def test_instantiates(self, qtbot):
        from src.ui.widgets.progress_panel import ProgressPanel
        panel = ProgressPanel()
        qtbot.addWidget(panel)
        assert panel is not None

    def test_set_progress_updates_bar(self, qtbot):
        from src.ui.widgets.progress_panel import ProgressPanel
        panel = ProgressPanel()
        qtbot.addWidget(panel)
        panel.set_progress(3, 10)
        assert panel._progress_bar.value() == 3
        assert panel._progress_bar.maximum() == 10

    def test_log_appends_text(self, qtbot):
        from src.ui.widgets.progress_panel import ProgressPanel
        panel = ProgressPanel()
        qtbot.addWidget(panel)
        panel.log("Test message")
        assert "Test message" in panel._log.toPlainText()


class TestMainWindow:
    def test_instantiates(self, qtbot):
        from src.ui.main_window import MainWindow
        window = MainWindow()
        qtbot.addWidget(window)
        assert window is not None

    def test_window_title(self, qtbot):
        from src.ui.main_window import MainWindow
        window = MainWindow()
        qtbot.addWidget(window)
        assert "Image Optimizer" in window.windowTitle()
