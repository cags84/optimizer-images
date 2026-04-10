def test_pyvips_importable():
    import pyvips
    major = pyvips.version(0)
    assert major is not None, "pyvips no devuelve versión"

def test_pillow_importable():
    from PIL import Image
    assert Image is not None

def test_pyside6_importable():
    from PySide6.QtWidgets import QApplication
    assert QApplication is not None
