import os
from pathlib import Path
from src.engine.base import ImageEngine


class PillowEngine(ImageEngine):
    """Motor de imágenes basado en Pillow (fallback)."""

    def _ext(self, path: str) -> str:
        return Path(path).suffix.lower().lstrip(".")

    def _pil_format(self, ext: str) -> str:
        mapping = {"jpg": "JPEG", "jpeg": "JPEG", "png": "PNG", "webp": "WEBP"}
        return mapping.get(ext, "JPEG")

    def get_info(self, path: str) -> dict:
        from PIL import Image
        with Image.open(path) as img:
            return {
                "width": img.width,
                "height": img.height,
                "size_bytes": os.path.getsize(path),
                "format": self._ext(path),
            }

    def compress(self, input_path: str, output_path: str, quality: int = 85) -> None:
        from PIL import Image
        ext = self._ext(input_path)
        pil_fmt = self._pil_format(ext)

        with Image.open(input_path) as img:
            # Convertir RGBA a RGB para JPG
            if pil_fmt == "JPEG" and img.mode in ("RGBA", "P"):
                img = img.convert("RGB")

            save_kwargs = {}
            if pil_fmt == "JPEG":
                save_kwargs = {"quality": quality, "optimize": True, "progressive": True}
            elif pil_fmt == "PNG":
                save_kwargs = {"optimize": True}

            img.save(output_path, format=pil_fmt, **save_kwargs)

    def resize_by_percent(self, input_path: str, output_path: str, percent: float) -> None:
        from PIL import Image
        with Image.open(input_path) as img:
            new_w = int(img.width * percent / 100)
            new_h = int(img.height * percent / 100)
            resized = img.resize((new_w, new_h), Image.LANCZOS)
            ext = self._ext(input_path)
            pil_fmt = self._pil_format(ext)
            if pil_fmt == "JPEG" and resized.mode in ("RGBA", "P"):
                resized = resized.convert("RGB")
            resized.save(output_path, format=pil_fmt)

    def resize_by_max_width(self, input_path: str, output_path: str, max_width: int) -> None:
        from PIL import Image
        with Image.open(input_path) as img:
            if img.width <= max_width:
                self.compress(input_path, output_path, quality=85)
                return
            ratio = max_width / img.width
            new_h = int(img.height * ratio)
            resized = img.resize((max_width, new_h), Image.LANCZOS)
            ext = self._ext(input_path)
            pil_fmt = self._pil_format(ext)
            if pil_fmt == "JPEG" and resized.mode in ("RGBA", "P"):
                resized = resized.convert("RGB")
            resized.save(output_path, format=pil_fmt)
