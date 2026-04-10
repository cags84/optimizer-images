from src.engine.base import ImageEngine


def get_engine() -> ImageEngine:
    """
    Retorna el mejor engine disponible.
    Prefiere VipsEngine (pyvips). Fallback a PillowEngine.
    """
    try:
        import pyvips  # noqa: F401 — verifica disponibilidad
        from src.engine.vips_engine import VipsEngine
        return VipsEngine()
    except ImportError:
        from src.engine.pillow_engine import PillowEngine
        return PillowEngine()
