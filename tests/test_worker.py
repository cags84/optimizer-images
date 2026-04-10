"""
Tests para OptimizerWorker (QThread).
Usamos pytest-qt para testear signals de Qt sin levantar una ventana.
"""
import os
import shutil
import tempfile
import pytest
from pathlib import Path


FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def temp_dirs():
    src = tempfile.mkdtemp()
    dst = tempfile.mkdtemp()
    # Copiar 3 imágenes de prueba
    shutil.copy(str(FIXTURES_DIR / "sample.jpg"), os.path.join(src, "img1.jpg"))
    shutil.copy(str(FIXTURES_DIR / "sample.jpg"), os.path.join(src, "img2.jpg"))
    shutil.copy(str(FIXTURES_DIR / "sample.png"), os.path.join(src, "img3.png"))
    yield src, dst
    shutil.rmtree(src, ignore_errors=True)
    shutil.rmtree(dst, ignore_errors=True)


@pytest.fixture
def image_files(temp_dirs):
    from src.service.scanner import ImageScanner
    src, _ = temp_dirs
    return ImageScanner().scan(src)


@pytest.fixture
def optimize_config(temp_dirs):
    from src.service.optimizer import OptimizeConfig
    _, dst = temp_dirs
    return OptimizeConfig(output_dir=dst, quality=60, strip_metadata=True)


class TestOptimizerWorker:

    def test_worker_instantiates(self, image_files, optimize_config):
        from PySide6.QtWidgets import QApplication
        import sys
        app = QApplication.instance() or QApplication(sys.argv)
        from src.worker.optimizer_worker import OptimizerWorker
        worker = OptimizerWorker(image_files=image_files, config=optimize_config)
        assert worker is not None

    def test_worker_runs_and_emits_batch_completed(self, qtbot, image_files, optimize_config):
        from src.worker.optimizer_worker import OptimizerWorker
        worker = OptimizerWorker(image_files=image_files, config=optimize_config)

        results_received = []

        def on_batch_completed(results):
            results_received.extend(results)

        worker.batch_completed.connect(on_batch_completed)

        with qtbot.waitSignal(worker.batch_completed, timeout=15000):
            worker.start()

        worker.wait()
        assert len(results_received) == 3

    def test_worker_emits_progress_signals(self, qtbot, image_files, optimize_config):
        from src.worker.optimizer_worker import OptimizerWorker
        worker = OptimizerWorker(image_files=image_files, config=optimize_config)

        progress_values = []

        def on_progress(current, total):
            progress_values.append((current, total))

        worker.progress.connect(on_progress)

        with qtbot.waitSignal(worker.batch_completed, timeout=15000):
            worker.start()

        worker.wait()
        assert len(progress_values) > 0
        # El total siempre debe ser 3
        assert all(total == 3 for _, total in progress_values)
        # El último valor de current debe ser 3
        assert progress_values[-1][0] == 3

    def test_worker_emits_file_completed_per_file(self, qtbot, image_files, optimize_config):
        from src.worker.optimizer_worker import OptimizerWorker
        worker = OptimizerWorker(image_files=image_files, config=optimize_config)

        file_results = []

        def on_file_completed(path, result):
            file_results.append((path, result))

        worker.file_completed.connect(on_file_completed)

        with qtbot.waitSignal(worker.batch_completed, timeout=15000):
            worker.start()

        worker.wait()
        assert len(file_results) == 3
        for path, result in file_results:
            assert isinstance(path, str)
            assert result is not None

    def test_worker_all_results_successful(self, qtbot, image_files, optimize_config):
        from src.worker.optimizer_worker import OptimizerWorker
        worker = OptimizerWorker(image_files=image_files, config=optimize_config)

        results_received = []
        worker.batch_completed.connect(results_received.extend)

        with qtbot.waitSignal(worker.batch_completed, timeout=15000):
            worker.start()

        worker.wait()
        assert all(r.success for r in results_received)

    def test_worker_can_be_cancelled(self, qtbot, image_files, optimize_config):
        from src.worker.optimizer_worker import OptimizerWorker
        # Usar muchas imágenes para dar tiempo a cancelar
        # Duplicar la lista para tener 6 archivos
        many_files = image_files * 3
        worker = OptimizerWorker(image_files=many_files, config=optimize_config)

        worker.start()
        # Cancelar inmediatamente
        worker.cancel()
        worker.wait(5000)  # esperar max 5 segundos
        # El worker debe haber terminado
        assert not worker.isRunning()
