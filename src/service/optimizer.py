import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from src.engine.base import ImageEngine


@dataclass
class OptimizeConfig:
    output_dir: str
    quality: int = 85
    resize_enabled: bool = False
    resize_mode: str = "percent"   # "percent" | "max_width"
    resize_value: float = 100      # porcentaje o ancho en px
    strip_metadata: bool = True


@dataclass
class OptimizationResult:
    input_path: str
    output_path: Optional[str]
    input_size_bytes: int
    output_size_bytes: int
    success: bool
    error: Optional[str] = None

    @property
    def savings_bytes(self) -> int:
        return max(0, self.input_size_bytes - self.output_size_bytes)

    @property
    def savings_percent(self) -> float:
        if self.input_size_bytes == 0:
            return 0.0
        return round(self.savings_bytes / self.input_size_bytes * 100, 1)


class ImageOptimizer:
    """Pipeline: Load → Resize → Compress → Save."""

    def __init__(self, engine: ImageEngine):
        self._engine = engine

    def optimize(self, input_path: str, config: OptimizeConfig) -> OptimizationResult:
        input_size = os.path.getsize(input_path)
        output_path = self._build_output_path(input_path, config.output_dir)

        try:
            os.makedirs(config.output_dir, exist_ok=True)

            if config.resize_enabled:
                if config.resize_mode == "percent":
                    self._engine.resize_by_percent(input_path, output_path, config.resize_value)
                elif config.resize_mode == "max_width":
                    self._engine.resize_by_max_width(input_path, output_path, int(config.resize_value))
            else:
                self._engine.compress(input_path, output_path, quality=config.quality)

            output_size = os.path.getsize(output_path)
            return OptimizationResult(
                input_path=input_path,
                output_path=output_path,
                input_size_bytes=input_size,
                output_size_bytes=output_size,
                success=True,
            )

        except Exception as exc:
            return OptimizationResult(
                input_path=input_path,
                output_path=None,
                input_size_bytes=input_size,
                output_size_bytes=0,
                success=False,
                error=str(exc),
            )

    def _build_output_path(self, input_path: str, output_dir: str) -> str:
        filename = Path(input_path).name
        return os.path.join(output_dir, filename)
