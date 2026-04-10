import os
from dataclasses import dataclass
from pathlib import Path
from typing import List


SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp"}


@dataclass
class ImageFile:
    path: str
    size_bytes: int
    format: str


class ImageScanner:
    """Escanea una carpeta y retorna lista de imágenes soportadas."""

    def scan(self, folder_path: str, recursive: bool = False) -> List[ImageFile]:
        path = Path(folder_path)
        if not path.exists():
            raise FileNotFoundError(f"Carpeta no encontrada: {folder_path}")

        results = []
        iterator = path.rglob("*") if recursive else path.glob("*")

        for file_path in sorted(iterator):
            if not file_path.is_file():
                continue
            ext = file_path.suffix.lower()
            if ext not in SUPPORTED_EXTENSIONS:
                continue
            results.append(ImageFile(
                path=str(file_path),
                size_bytes=file_path.stat().st_size,
                format=ext.lstrip("."),
            ))

        return results
