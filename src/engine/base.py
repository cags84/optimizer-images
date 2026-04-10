from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass
class ImageInfo:
    width: int
    height: int
    size_bytes: int
    format: str


class ImageEngine(ABC):
    """Interfaz común para todos los motores de procesamiento de imágenes."""

    @abstractmethod
    def get_info(self, path: str) -> dict:
        """Retorna dict con width, height, size_bytes, format."""
        ...

    @abstractmethod
    def compress(self, input_path: str, output_path: str, quality: int = 85) -> None:
        """Comprime imagen manteniendo formato original."""
        ...

    @abstractmethod
    def resize_by_percent(self, input_path: str, output_path: str, percent: float) -> None:
        """Redimensiona por porcentaje (50 = mitad). Mantiene aspect ratio."""
        ...

    @abstractmethod
    def resize_by_max_width(self, input_path: str, output_path: str, max_width: int) -> None:
        """Redimensiona al ancho máximo. Si imagen es menor, no la agranda."""
        ...
