# optimizer-images-windows.spec
# PyInstaller spec para Image Optimizer Desktop App
# Windows target

import sys
import os
import site
from pathlib import Path
import pyvips

block_cipher = None

# ── Localizar binarios nativos de pyvips (Windows: .dll) ────────────────────
vips_binaries = []

# Buscar en site-packages para pyvips-binary DLLs
for site_dir in site.getsitepackages():
    site_path = Path(site_dir)

    # pyvips_binary.libs/ o pyvips_binary.dylibs/ (nombre puede variar en Windows)
    for subdir_name in ['pyvips_binary.libs', 'pyvips_binary.dylibs', 'pyvips.libs']:
        subdir = site_path / subdir_name
        if subdir.exists():
            for f in subdir.iterdir():
                if f.suffix in ('.dll', '.pyd', '.so'):
                    vips_binaries.append((str(f), subdir_name))

    # _libvips extension module
    for ext_name in ['_libvips.pyd', '_libvips.dll']:
        ext_path = site_path / ext_name
        if ext_path.exists():
            vips_binaries.append((str(ext_path), '.'))

    # libvips DLLs sueltas en site-packages
    for dll in site_path.glob('libvips*.dll'):
        vips_binaries.append((str(dll), '.'))
    for dll in site_path.glob('vips*.dll'):
        vips_binaries.append((str(dll), '.'))

print(f"[spec] Found {len(vips_binaries)} vips binary files:")
for src, dst in vips_binaries:
    print(f"  {src} -> {dst}")

# ── Analysis ──────────────────────────────────────────────────────────────────
a = Analysis(
    ['src/main.py'],
    pathex=['.'],
    binaries=vips_binaries,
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
    console=False,  # GUI app, sin ventana de consola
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
