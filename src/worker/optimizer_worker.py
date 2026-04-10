from typing import List

from PySide6.QtCore import QThread, Signal

from src.engine.factory import get_engine
from src.service.optimizer import ImageOptimizer, OptimizeConfig, OptimizationResult
from src.service.scanner import ImageFile


class OptimizerWorker(QThread):
    """
    Worker que procesa imágenes en background.

    Signals:
        progress(current, total)         — progreso del batch
        file_completed(path, result)     — por cada archivo procesado
        batch_completed(list[result])    — cuando termina todo el batch
        error(message)                   — error crítico (no por archivo individual)
    """

    progress = Signal(int, int)
    file_completed = Signal(str, object)
    batch_completed = Signal(list)
    error = Signal(str)

    def __init__(
        self,
        image_files: List[ImageFile],
        config: OptimizeConfig,
        max_workers: int = 2,
        parent=None,
    ):
        super().__init__(parent)
        self._image_files = image_files
        self._config = config
        self._max_workers = max_workers
        self._is_cancelled = False
        self._optimizer = ImageOptimizer(engine=get_engine())

    def cancel(self) -> None:
        """Solicita la cancelación del procesamiento."""
        self._is_cancelled = True

    def run(self) -> None:
        """Ejecutado en el thread secundario."""
        total = len(self._image_files)
        results: List[OptimizationResult] = []
        completed = 0

        for img_file in self._image_files:
            if self._is_cancelled:
                break

            try:
                result = self._optimizer.optimize(img_file.path, self._config)
            except Exception as exc:
                import os
                result = OptimizationResult(
                    input_path=img_file.path,
                    output_path=None,
                    input_size_bytes=os.path.getsize(img_file.path) if os.path.exists(img_file.path) else 0,
                    output_size_bytes=0,
                    success=False,
                    error=str(exc),
                )

            results.append(result)
            completed += 1
            self.file_completed.emit(img_file.path, result)
            self.progress.emit(completed, total)

        self.batch_completed.emit(results)
