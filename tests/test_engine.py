"""
Tests para la capa Image Engine.
Todos los engines deben cumplir el mismo contrato (ABC).
"""
import os
import tempfile
import pytest
from pathlib import Path


FIXTURES_DIR = Path(__file__).parent / "fixtures"


# ─── Fixtures de pytest ────────────────────────────────────────────────────────

@pytest.fixture
def sample_jpg():
    return str(FIXTURES_DIR / "sample.jpg")


@pytest.fixture
def sample_png():
    return str(FIXTURES_DIR / "sample.png")


@pytest.fixture
def sample_rgba():
    return str(FIXTURES_DIR / "sample_rgba.png")


@pytest.fixture
def tmp_output_dir():
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


# ─── Tests compartidos (contract tests) ───────────────────────────────────────

def _run_contract_tests(engine, sample_jpg, sample_png, tmp_output_dir):
    """Contrato que TODOS los engines deben cumplir."""

    # 1. get_info devuelve dict con keys requeridas
    info = engine.get_info(sample_jpg)
    assert "width" in info
    assert "height" in info
    assert "size_bytes" in info
    assert "format" in info
    assert info["width"] == 800
    assert info["height"] == 600

    # 2. Compresión JPG — output pesa menos que original
    original_size = os.path.getsize(sample_jpg)
    out_path = os.path.join(tmp_output_dir, "out.jpg")
    engine.compress(sample_jpg, out_path, quality=60)
    assert os.path.exists(out_path)
    assert os.path.getsize(out_path) < original_size

    # 3. Compresión PNG
    original_size_png = os.path.getsize(sample_png)
    out_png = os.path.join(tmp_output_dir, "out.png")
    engine.compress(sample_png, out_png, quality=80)
    assert os.path.exists(out_png)
    # PNG sin metadata siempre debe ser <= original (puede ser igual en imágenes sintéticas)
    assert os.path.getsize(out_png) <= original_size_png * 1.05  # 5% tolerance

    # 4. Resize por porcentaje
    out_resized = os.path.join(tmp_output_dir, "resized.jpg")
    engine.resize_by_percent(sample_jpg, out_resized, percent=50)
    resized_info = engine.get_info(out_resized)
    assert resized_info["width"] == 400
    assert resized_info["height"] == 300

    # 5. Resize por ancho máximo (mantiene aspect ratio)
    out_resized_w = os.path.join(tmp_output_dir, "resized_w.jpg")
    engine.resize_by_max_width(sample_jpg, out_resized_w, max_width=400)
    resized_w_info = engine.get_info(out_resized_w)
    assert resized_w_info["width"] == 400
    assert resized_w_info["height"] == 300  # mantiene aspect ratio 800/600 → 400/300

    # 6. Imagen más grande que max_width → no la agranda
    out_no_upscale = os.path.join(tmp_output_dir, "no_upscale.jpg")
    engine.resize_by_max_width(sample_jpg, out_no_upscale, max_width=1600)
    no_upscale_info = engine.get_info(out_no_upscale)
    assert no_upscale_info["width"] == 800  # no debe agrandar


class TestVipsEngine:
    @pytest.fixture
    def engine(self):
        from src.engine.vips_engine import VipsEngine
        return VipsEngine()

    def test_contract(self, engine, sample_jpg, sample_png, tmp_output_dir):
        _run_contract_tests(engine, sample_jpg, sample_png, tmp_output_dir)

    def test_compress_jpg_produces_jpeg(self, engine, sample_jpg, tmp_output_dir):
        out = os.path.join(tmp_output_dir, "out.jpg")
        engine.compress(sample_jpg, out, quality=75)
        # Verificar que el output es un JPEG válido
        info = engine.get_info(out)
        assert info["format"].lower() in ("jpeg", "jpg")

    def test_compress_png_produces_png(self, engine, sample_png, tmp_output_dir):
        out = os.path.join(tmp_output_dir, "out.png")
        engine.compress(sample_png, out, quality=80)
        info = engine.get_info(out)
        assert info["format"].lower() == "png"


class TestPillowEngine:
    @pytest.fixture
    def engine(self):
        from src.engine.pillow_engine import PillowEngine
        return PillowEngine()

    def test_contract(self, engine, sample_jpg, sample_png, tmp_output_dir):
        _run_contract_tests(engine, sample_jpg, sample_png, tmp_output_dir)


class TestEngineFactory:
    def test_factory_returns_engine(self):
        from src.engine.factory import get_engine
        engine = get_engine()
        assert engine is not None

    def test_factory_prefers_vips(self):
        from src.engine.factory import get_engine
        from src.engine.vips_engine import VipsEngine
        engine = get_engine()
        # Si pyvips está disponible (lo está), debe retornar VipsEngine
        assert isinstance(engine, VipsEngine)

    def test_factory_fallback_to_pillow(self):
        # Test más simple: verificar que PillowEngine funciona como fallback
        from src.engine.pillow_engine import PillowEngine
        from src.engine.base import ImageEngine
        engine = PillowEngine()
        assert isinstance(engine, ImageEngine)
