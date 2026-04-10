# Implementation Plan — Image Optimizer Desktop App

## Stack
- Python 3.13+
- pyvips (main engine) + Pillow (fallback)
- PySide6 (Qt GUI)
- PyInstaller (packaging)
- pytest (testing)

## Architecture
UI (Qt) → Controller → Service → ImageEngine (pyvips/Pillow) → Worker Pool

## Phases

### Paso 0 — Setup
- Git init, trunk-based branching
- pyproject.toml, requirements.txt
- Base directory structure
- Smoke tests

### Paso 1 — Image Engine
- Abstract Base Class ImageEngine
- VipsEngine (pyvips): load/save/resize/strip_metadata
- PillowEngine (fallback)
- Factory pattern with auto-detection
- TDD: tests first

### Paso 2 — Service Layer
- scanner.py: folder scan, filter by extension, return ImageFile list
- optimizer.py: pipeline Load→StripMetadata→Resize→Compress→Save
- Returns OptimizationResult with savings stats
- TDD: tests first

### Paso 3 — Worker (QThread)
- optimizer_worker.py inherits QThread
- Signals: progress(int,int), file_completed(str, result), batch_completed(list), error(str)
- Uses ThreadPoolExecutor internally (2-4 workers — pyvips is already multithreaded)
- Cancellation support via _is_cancelled flag

### Paso 4 — GUI (PySide6)
- main_window.py: main layout
- folder_picker.py: source/dest folder selection with QFileDialog
- settings_panel.py: quality slider, resize options, metadata checkbox
- file_list.py: QTableWidget with file status
- progress_panel.py: QProgressBar + logs + start/cancel buttons
- Signal/Slot wiring between all components

### Paso 5 — Integration Testing
- End-to-end test with temp folder of real images
- Verify output files smaller than inputs
- Verify dimensions correct when resize enabled
- Verify EXIF stripped when metadata removal enabled

### Paso 6 — PyInstaller Packaging
- optimizer-images.spec file
- Handle libvips native library bundling
- Test on clean machine (no Python installed)
- macOS: .app bundle → .dmg
- Windows: .exe

### Paso 7 — CI/CD GitHub Actions
- Trigger on tag push v*
- Matrix: macos-latest + windows-latest
- Build → test → package → upload artifacts → create release

### Paso 8 — Polish
- Drag & drop folders
- QSettings for last-used paths
- Final summary stats
- Error handling for permissions/disk-full scenarios

## Git Workflow
- main = trunk
- Each Paso = short-lived feature branch feat/paso-X-name
- Merge to main after tests pass
- Delete feature branch after merge

## Key Decisions
- pyvips primary, Pillow fallback (5-10x faster, 4-5x less RAM)
- PySide6 over PyQt6 (LGPL license)
- QThread + Signals for background processing
- PyInstaller over Nuitka (better PySide6 ecosystem)
- GitHub Actions for cross-platform builds (PyInstaller is NOT a cross-compiler)
