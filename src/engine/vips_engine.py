import os
from pathlib import Path
from src.engine.base import ImageEngine


class VipsEngine(ImageEngine):
    """Motor de imágenes basado en pyvips (libvips)."""

    def _load(self, path: str):
        import pyvips
        return pyvips.Image.new_from_file(path, access="sequential")

    def _ext(self, path: str) -> str:
        return Path(path).suffix.lower().lstrip(".")

    def get_info(self, path: str) -> dict:
        import pyvips
        img = pyvips.Image.new_from_file(path)
        return {
            "width": img.width,
            "height": img.height,
            "size_bytes": os.path.getsize(path),
            "format": self._ext(path),
        }

    def compress(self, input_path: str, output_path: str, quality: int = 85) -> None:
        import pyvips
        ext = self._ext(input_path)
        img = pyvips.Image.new_from_file(input_path)

        if ext in ("jpg", "jpeg"):
            img.jpegsave(output_path, Q=quality, optimize_coding=True, strip=True, interlace=True)
        elif ext == "png":
            img.pngsave(output_path, compression=9, strip=True)
        elif ext == "webp":
            img.webpsave(output_path, Q=quality, strip=True)
        else:
            img.jpegsave(output_path, Q=quality, strip=True)

    def resize_by_percent(self, input_path: str, output_path: str, percent: float) -> None:
        import pyvips
        scale = percent / 100.0
        img = pyvips.Image.new_from_file(input_path)
        resized = img.resize(scale)
        ext = self._ext(input_path)
        self._save_same_format(resized, output_path, ext)

    def resize_by_max_width(self, input_path: str, output_path: str, max_width: int) -> None:
        import pyvips
        img = pyvips.Image.new_from_file(input_path)
        if img.width <= max_width:
            # No agrandar — solo copiar comprimido
            self.compress(input_path, output_path, quality=85)
            return
        scale = max_width / img.width
        resized = img.resize(scale)
        ext = self._ext(input_path)
        self._save_same_format(resized, output_path, ext)

    def _save_same_format(self, img, output_path: str, ext: str, quality: int = 85) -> None:
        if ext in ("jpg", "jpeg"):
            img.jpegsave(output_path, Q=quality, optimize_coding=True, strip=True)
        elif ext == "png":
            img.pngsave(output_path, compression=9, strip=True)
        elif ext == "webp":
            img.webpsave(output_path, Q=quality, strip=True)
        else:
            img.jpegsave(output_path, Q=quality, strip=True)
