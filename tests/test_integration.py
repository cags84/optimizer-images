"""
Tests de integración E2E — verifica el stack completo funcionando junto.
"""
import os
import shutil
import tempfile
from pathlib import Path

import pytest

FIXTURES_DIR = Path(__file__).parent / "fixtures"


@pytest.fixture
def source_dir():
    """Directorio temporal con imágenes variadas."""
    tmpdir = tempfile.mkdtemp()
    shutil.copy(str(FIXTURES_DIR / "large.jpg"), os.path.join(tmpdir, "photo_large.jpg"))
    shutil.copy(str(FIXTURES_DIR / "large.jpg"), os.path.join(tmpdir, "photo_copy.jpg"))
    shutil.copy(str(FIXTURES_DIR / "large.png"), os.path.join(tmpdir, "graphic.png"))
    shutil.copy(str(FIXTURES_DIR / "sample.jpg"), os.path.join(tmpdir, "small.jpg"))
    # Archivo corrupto mezclado
    with open(os.path.join(tmpdir, "corrupt.jpg"), "wb") as f:
        f.write(b"\xFF\xD8\xFF" + b"GARBAGE" * 100)  # header JPEG falso
    # Archivo no imagen (debe ser ignorado por el scanner)
    with open(os.path.join(tmpdir, "readme.txt"), "w") as f:
        f.write("not an image")
    yield tmpdir
    shutil.rmtree(tmpdir)


@pytest.fixture
def output_dir():
    tmpdir = tempfile.mkdtemp()
    yield tmpdir
    shutil.rmtree(tmpdir)


# ─── E2E: Scanner → Optimizer ─────────────────────────────────────────────────

class TestScannerToOptimizer:

    def test_full_batch_compress_only(self, source_dir, output_dir):
        """Escanear carpeta y comprimir todas las imágenes válidas."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import ImageOptimizer, OptimizeConfig
        from src.engine.factory import get_engine

        scanner = ImageScanner()
        optimizer = ImageOptimizer(engine=get_engine())
        config = OptimizeConfig(output_dir=output_dir, quality=60, strip_metadata=True)

        files = scanner.scan(source_dir)
        # 4 imágenes válidas + 1 corrupta que el scanner incluye (es .jpg)
        assert len(files) == 5

        results = [optimizer.optimize(f.path, config) for f in files]

        successful = [r for r in results if r.success]
        failed = [r for r in results if not r.success]

        # Al menos las 4 imágenes reales deben tener éxito
        assert len(successful) >= 4
        # El archivo corrupto debe fallar sin crashear el proceso
        assert len(failed) >= 1

    def test_compress_reduces_large_jpg(self, source_dir, output_dir):
        """Verificar que large.jpg se reduce significativamente."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import ImageOptimizer, OptimizeConfig
        from src.engine.factory import get_engine

        scanner = ImageScanner()
        optimizer = ImageOptimizer(engine=get_engine())
        config = OptimizeConfig(output_dir=output_dir, quality=60, strip_metadata=True)

        files = scanner.scan(source_dir)
        large_jpg = next(f for f in files if "photo_large" in f.path)
        result = optimizer.optimize(large_jpg.path, config)

        assert result.success
        assert result.savings_percent > 0  # debe ser menor
        assert result.output_size_bytes < result.input_size_bytes

    def test_output_files_exist_on_disk(self, source_dir, output_dir):
        """Todos los archivos exitosos deben existir en el output_dir."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import ImageOptimizer, OptimizeConfig
        from src.engine.factory import get_engine

        scanner = ImageScanner()
        optimizer = ImageOptimizer(engine=get_engine())
        config = OptimizeConfig(output_dir=output_dir, quality=75)

        files = scanner.scan(source_dir)
        results = [optimizer.optimize(f.path, config) for f in files]

        for result in results:
            if result.success:
                assert os.path.exists(result.output_path), \
                    f"Output file should exist: {result.output_path}"

    def test_format_preserved_after_optimization(self, source_dir, output_dir):
        """JPGs siguen siendo JPGs, PNGs siguen siendo PNGs."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import ImageOptimizer, OptimizeConfig
        from src.engine.factory import get_engine

        scanner = ImageScanner()
        optimizer = ImageOptimizer(engine=get_engine())
        config = OptimizeConfig(output_dir=output_dir, quality=75)

        files = scanner.scan(source_dir)
        for f in files:
            result = optimizer.optimize(f.path, config)
            if result.success:
                input_ext = Path(f.path).suffix.lower()
                output_ext = Path(result.output_path).suffix.lower()
                assert input_ext == output_ext, \
                    f"Format changed: {input_ext} → {output_ext} for {f.path}"

    def test_resize_by_max_width(self, source_dir, output_dir):
        """Resize por ancho máximo funciona E2E."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import ImageOptimizer, OptimizeConfig
        from src.engine.factory import get_engine

        scanner = ImageScanner()
        engine = get_engine()
        optimizer = ImageOptimizer(engine=engine)
        config = OptimizeConfig(
            output_dir=output_dir,
            quality=80,
            resize_enabled=True,
            resize_mode="max_width",
            resize_value=800,
        )

        files = scanner.scan(source_dir)
        large_jpg = next(f for f in files if "photo_large" in f.path)
        result = optimizer.optimize(large_jpg.path, config)

        assert result.success
        info = engine.get_info(result.output_path)
        assert info["width"] <= 800

    def test_corrupt_file_does_not_stop_batch(self, source_dir, output_dir):
        """Un archivo corrupto no detiene el procesamiento del resto."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import ImageOptimizer, OptimizeConfig
        from src.engine.factory import get_engine

        scanner = ImageScanner()
        optimizer = ImageOptimizer(engine=get_engine())
        config = OptimizeConfig(output_dir=output_dir, quality=80)

        files = scanner.scan(source_dir)
        results = []
        for f in files:
            result = optimizer.optimize(f.path, config)
            results.append(result)

        # Verificar que procesamos TODOS los archivos (no nos detuvimos)
        assert len(results) == len(files)
        # Al menos 4 exitosos (las 4 imágenes válidas)
        successful = sum(1 for r in results if r.success)
        assert successful >= 4


# ─── E2E: Scanner → Worker → Signals ─────────────────────────────────────────

class TestScannerToWorker:

    def test_worker_processes_full_batch(self, qtbot, source_dir, output_dir):
        """Worker procesa batch completo y emite batch_completed."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import OptimizeConfig
        from src.worker.optimizer_worker import OptimizerWorker

        scanner = ImageScanner()
        files = scanner.scan(source_dir)
        config = OptimizeConfig(output_dir=output_dir, quality=60, strip_metadata=True)

        worker = OptimizerWorker(image_files=files, config=config)
        all_results = []

        worker.batch_completed.connect(all_results.extend)

        with qtbot.waitSignal(worker.batch_completed, timeout=30000):
            worker.start()

        worker.wait()
        assert len(all_results) == len(files)

    def test_worker_progress_reaches_100_percent(self, qtbot, source_dir, output_dir):
        """El progreso llega al 100% al finalizar."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import OptimizeConfig
        from src.worker.optimizer_worker import OptimizerWorker

        scanner = ImageScanner()
        files = scanner.scan(source_dir)
        config = OptimizeConfig(output_dir=output_dir, quality=70)

        worker = OptimizerWorker(image_files=files, config=config)
        last_progress = [0, 0]

        def on_progress(current, total):
            last_progress[0] = current
            last_progress[1] = total

        worker.progress.connect(on_progress)

        with qtbot.waitSignal(worker.batch_completed, timeout=30000):
            worker.start()

        worker.wait()
        assert last_progress[0] == last_progress[1]
        assert last_progress[0] == len(files)

    def test_worker_successful_files_exist_on_disk(self, qtbot, source_dir, output_dir):
        """Todos los archivos exitosos del worker existen en el output_dir."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import OptimizeConfig
        from src.worker.optimizer_worker import OptimizerWorker

        scanner = ImageScanner()
        files = scanner.scan(source_dir)
        config = OptimizeConfig(output_dir=output_dir, quality=75)

        worker = OptimizerWorker(image_files=files, config=config)
        all_results = []
        worker.batch_completed.connect(all_results.extend)

        with qtbot.waitSignal(worker.batch_completed, timeout=30000):
            worker.start()

        worker.wait()

        for result in all_results:
            if result.success:
                assert os.path.exists(result.output_path), \
                    f"Expected output file on disk: {result.output_path}"


# ─── E2E: Savings verification ────────────────────────────────────────────────

class TestSavingsVerification:

    def test_batch_total_savings_positive(self, source_dir, output_dir):
        """El ahorro total de bytes del batch debe ser positivo."""
        from src.service.scanner import ImageScanner
        from src.service.optimizer import ImageOptimizer, OptimizeConfig
        from src.engine.factory import get_engine

        scanner = ImageScanner()
        optimizer = ImageOptimizer(engine=get_engine())
        config = OptimizeConfig(output_dir=output_dir, quality=50, strip_metadata=True)

        files = scanner.scan(source_dir)
        results = [optimizer.optimize(f.path, config) for f in files]

        total_input = sum(r.input_size_bytes for r in results if r.success)
        total_output = sum(r.output_size_bytes for r in results if r.success)

        assert total_output < total_input, \
            f"Expected total output ({total_output}) < total input ({total_input})"
