"""
Tests para la capa de servicios: Scanner y Optimizer.
"""
import os
import shutil
import tempfile
import pytest
from pathlib import Path


FIXTURES_DIR = Path(__file__).parent / "fixtures"


# ─── Fixtures de pytest ────────────────────────────────────────────────────────

@pytest.fixture
def temp_source_dir():
    """Carpeta temporal con imágenes de prueba."""
    tmpdir = tempfile.mkdtemp()
    # Copiar fixtures al directorio temporal
    shutil.copy(str(FIXTURES_DIR / "sample.jpg"), os.path.join(tmpdir, "photo1.jpg"))
    shutil.copy(str(FIXTURES_DIR / "sample.jpg"), os.path.join(tmpdir, "photo2.jpeg"))
    shutil.copy(str(FIXTURES_DIR / "sample.png"), os.path.join(tmpdir, "icon.png"))
    # Crear un subdirectorio con más imágenes
    subdir = os.path.join(tmpdir, "subfolder")
    os.makedirs(subdir)
    shutil.copy(str(FIXTURES_DIR / "sample.jpg"), os.path.join(subdir, "nested.jpg"))
    # Crear archivos que NO son imágenes
    open(os.path.join(tmpdir, "readme.txt"), "w").close()
    open(os.path.join(tmpdir, "data.csv"), "w").close()
    open(os.path.join(tmpdir, ".hidden_file"), "w").close()
    yield tmpdir
    shutil.rmtree(tmpdir)


@pytest.fixture
def temp_output_dir():
    tmpdir = tempfile.mkdtemp()
    yield tmpdir
    shutil.rmtree(tmpdir)


# ─── Tests de Scanner ──────────────────────────────────────────────────────────

class TestScanner:
    def test_scan_returns_image_files(self, temp_source_dir):
        from src.service.scanner import ImageScanner
        scanner = ImageScanner()
        results = scanner.scan(temp_source_dir)
        assert len(results) >= 3  # photo1.jpg, photo2.jpeg, icon.png (sin subfolder)

    def test_scan_ignores_non_images(self, temp_source_dir):
        from src.service.scanner import ImageScanner
        scanner = ImageScanner()
        results = scanner.scan(temp_source_dir)
        paths = [r.path for r in results]
        assert not any(p.endswith(".txt") for p in paths)
        assert not any(p.endswith(".csv") for p in paths)

    def test_scan_recursive_finds_nested(self, temp_source_dir):
        from src.service.scanner import ImageScanner
        scanner = ImageScanner()
        results = scanner.scan(temp_source_dir, recursive=True)
        paths = [r.path for r in results]
        assert any("nested.jpg" in p for p in paths)
        assert len(results) == 4  # 3 en root + 1 en subfolder

    def test_scan_non_recursive_skips_subfolders(self, temp_source_dir):
        from src.service.scanner import ImageScanner
        scanner = ImageScanner()
        results = scanner.scan(temp_source_dir, recursive=False)
        paths = [r.path for r in results]
        assert not any("nested.jpg" in p for p in paths)

    def test_image_file_has_required_fields(self, temp_source_dir):
        from src.service.scanner import ImageScanner
        scanner = ImageScanner()
        results = scanner.scan(temp_source_dir)
        for img_file in results:
            assert hasattr(img_file, "path")
            assert hasattr(img_file, "size_bytes")
            assert hasattr(img_file, "format")
            assert img_file.size_bytes > 0
            assert img_file.format in ("jpg", "jpeg", "png", "webp")

    def test_scan_empty_folder(self, temp_output_dir):
        from src.service.scanner import ImageScanner
        scanner = ImageScanner()
        results = scanner.scan(temp_output_dir)
        assert results == []

    def test_scan_nonexistent_folder_raises(self):
        from src.service.scanner import ImageScanner
        scanner = ImageScanner()
        with pytest.raises(FileNotFoundError):
            scanner.scan("/nonexistent/path/that/does/not/exist")


# ─── Tests de Optimizer ────────────────────────────────────────────────────────

class TestOptimizer:
    @pytest.fixture
    def optimizer(self):
        from src.service.optimizer import ImageOptimizer
        from src.engine.factory import get_engine
        return ImageOptimizer(engine=get_engine())

    @pytest.fixture
    def sample_jpg(self, temp_source_dir):
        return os.path.join(temp_source_dir, "photo1.jpg")

    @pytest.fixture
    def sample_png(self, temp_source_dir):
        return os.path.join(temp_source_dir, "icon.png")

    def test_optimize_jpg_returns_result(self, optimizer, sample_jpg, temp_output_dir):
        from src.service.optimizer import OptimizeConfig
        config = OptimizeConfig(
            output_dir=temp_output_dir,
            quality=60,
            resize_enabled=False,
            strip_metadata=True,
        )
        result = optimizer.optimize(sample_jpg, config)
        assert result is not None
        assert result.success is True
        assert result.input_path == sample_jpg
        assert result.output_path is not None
        assert os.path.exists(result.output_path)

    def test_optimize_reduces_file_size(self, optimizer, sample_jpg, temp_output_dir):
        from src.service.optimizer import OptimizeConfig
        config = OptimizeConfig(
            output_dir=temp_output_dir,
            quality=40,
            resize_enabled=False,
            strip_metadata=True,
        )
        result = optimizer.optimize(sample_jpg, config)
        assert result.output_size_bytes < result.input_size_bytes

    def test_optimize_with_resize_by_percent(self, optimizer, sample_jpg, temp_output_dir):
        from src.service.optimizer import OptimizeConfig
        from src.engine.factory import get_engine
        config = OptimizeConfig(
            output_dir=temp_output_dir,
            quality=80,
            resize_enabled=True,
            resize_mode="percent",
            resize_value=50,
            strip_metadata=False,
        )
        result = optimizer.optimize(sample_jpg, config)
        assert result.success is True
        engine = get_engine()
        info = engine.get_info(result.output_path)
        assert info["width"] == 400
        assert info["height"] == 300

    def test_optimize_with_resize_by_max_width(self, optimizer, sample_jpg, temp_output_dir):
        from src.service.optimizer import OptimizeConfig
        from src.engine.factory import get_engine
        config = OptimizeConfig(
            output_dir=temp_output_dir,
            quality=80,
            resize_enabled=True,
            resize_mode="max_width",
            resize_value=400,
            strip_metadata=False,
        )
        result = optimizer.optimize(sample_jpg, config)
        assert result.success is True
        engine = get_engine()
        info = engine.get_info(result.output_path)
        assert info["width"] == 400

    def test_optimize_preserves_format(self, optimizer, sample_jpg, sample_png, temp_output_dir):
        from src.service.optimizer import OptimizeConfig
        config = OptimizeConfig(output_dir=temp_output_dir, quality=80)

        result_jpg = optimizer.optimize(sample_jpg, config)
        result_png = optimizer.optimize(sample_png, config)

        assert result_jpg.output_path.endswith(".jpg") or result_jpg.output_path.endswith(".jpeg")
        assert result_png.output_path.endswith(".png")

    def test_optimize_output_to_same_dir(self, optimizer, sample_jpg, temp_output_dir):
        from src.service.optimizer import OptimizeConfig
        config = OptimizeConfig(output_dir=temp_output_dir, quality=80)
        result = optimizer.optimize(sample_jpg, config)
        assert os.path.dirname(result.output_path) == temp_output_dir

    def test_optimize_savings_percent(self, optimizer, sample_jpg, temp_output_dir):
        from src.service.optimizer import OptimizeConfig
        config = OptimizeConfig(output_dir=temp_output_dir, quality=40, strip_metadata=True)
        result = optimizer.optimize(sample_jpg, config)
        assert 0 <= result.savings_percent <= 100

    def test_optimize_handles_corrupt_file_gracefully(self, optimizer, temp_output_dir):
        from src.service.optimizer import OptimizeConfig
        # Crear un archivo corrupto
        corrupt_path = os.path.join(temp_output_dir, "corrupt.jpg")
        with open(corrupt_path, "wb") as f:
            f.write(b"NOT_A_REAL_IMAGE_DATA_GARBAGE")
        config = OptimizeConfig(output_dir=temp_output_dir, quality=80)
        # No debe lanzar excepción — retorna result con success=False
        result = optimizer.optimize(corrupt_path, config)
        assert result.success is False
        assert result.error is not None

    def test_optimize_png(self, optimizer, sample_png, temp_output_dir):
        from src.service.optimizer import OptimizeConfig
        config = OptimizeConfig(output_dir=temp_output_dir, quality=80, strip_metadata=True)
        result = optimizer.optimize(sample_png, config)
        assert result.success is True
        assert os.path.exists(result.output_path)
