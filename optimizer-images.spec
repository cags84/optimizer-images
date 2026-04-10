# optimizer-images.spec
# PyInstaller spec para Image Optimizer Desktop App
# macOS target

import sys
import os
from pathlib import Path
import site

block_cipher = None

# ── Localizar binarios nativos de pyvips ──────────────────────────────────────
# pyvips-binary instala los .dylib en pyvips_binary.dylibs/ dentro de site-packages
# y el módulo de extensión _libvips.abi3.so en la raíz de site-packages

site_packages = Path(site.getsitepackages()[0])

vips_binaries = []

# 1. libvips.42.dylib y cualquier otro .dylib en pyvips_binary.dylibs/
vips_dylibs_dir = site_packages / 'pyvips_binary.dylibs'
if vips_dylibs_dir.exists():
    for f in vips_dylibs_dir.iterdir():
        if f.suffix in ('.dylib', '.so', '.dll'):
            vips_binaries.append((str(f), 'pyvips_binary.dylibs'))

# 2. _libvips.abi3.so — módulo de extensión C que carga libvips
libvips_so = site_packages / '_libvips.abi3.so'
if libvips_so.exists():
    vips_binaries.append((str(libvips_so), '.'))

print(f"[spec] Found {len(vips_binaries)} vips binary files:")
for src, dst in vips_binaries:
    print(f"  {src} -> {dst}")

# ── Localizar también los .dylib de Pillow ────────────────────────────────────
# PIL incluye sus propios .dylib en PIL/.dylibs/ — PyInstaller debería detectarlos
# automáticamente, pero los listamos por seguridad
pil_dylibs_dir = site_packages / 'PIL' / '.dylibs'
pil_binaries = []
if pil_dylibs_dir.exists():
    for f in pil_dylibs_dir.iterdir():
        if f.suffix in ('.dylib', '.so'):
            pil_binaries.append((str(f), 'PIL/.dylibs'))

# ── Analysis ──────────────────────────────────────────────────────────────────
a = Analysis(
    ['src/main.py'],
    pathex=['.'],  # root del proyecto en sys.path para imports src.*
    binaries=vips_binaries + pil_binaries,
    datas=[
        ('src/', 'src/'),
    ],
    hiddenimports=[
        'pyvips',
        'cffi',
        'cffi.backend_ctypes',
        '_cffi_backend',
        'PIL',
        'PIL.Image',
        'PIL.ImageDraw',
        'PIL.JpegImagePlugin',
        'PIL.PngImagePlugin',
        'PIL.WebPImagePlugin',
        'PySide6.QtCore',
        'PySide6.QtGui',
        'PySide6.QtWidgets',
        'src.app',
        'src.engine.vips_engine',
        'src.engine.pillow_engine',
        'src.engine.factory',
        'src.service.scanner',
        'src.service.optimizer',
        'src.worker.optimizer_worker',
        'src.ui.main_window',
        'src.ui.widgets.folder_picker',
        'src.ui.widgets.settings_panel',
        'src.ui.widgets.file_list',
        'src.ui.widgets.progress_panel',
        'src.config.settings',
    ],
    hookspath=['hooks/'],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        'PyQt5',
        'PyQt6',
        'PySide2',
        'tkinter',
        'unittest',
        'pytest',
        'PySide6.QtWebEngine',
        'PySide6.QtWebEngineWidgets',
        'PySide6.QtWebEngineCore',
        'PySide6.QtMultimedia',
        'PySide6.QtMultimediaWidgets',
        'PySide6.Qt3DCore',
        'PySide6.Qt3DRender',
        'PySide6.QtDataVisualization',
        'PySide6.QtCharts',
        'PySide6.QtQuick',
        'PySide6.QtQml',
    ],
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name='ImageOptimizer',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=False,
    console=False,  # No mostrar consola en macOS
    argv_emulation=False,
    icon=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=False,
    upx_exclude=[],
    name='ImageOptimizer',
)

# ── macOS .app bundle ─────────────────────────────────────────────────────────
app = BUNDLE(
    coll,
    name='ImageOptimizer.app',
    icon=None,
    bundle_identifier='com.optimizer-images.imageoptimizer',
    info_plist={
        'CFBundleName': 'Image Optimizer',
        'CFBundleDisplayName': 'Image Optimizer',
        'CFBundleShortVersionString': '0.1.0',
        'CFBundleVersion': '0.1.0',
        'NSHighResolutionCapable': True,
        'LSApplicationCategoryType': 'public.app-category.photography',
        'NSHumanReadableCopyright': 'Copyright 2026',
    },
)
