"""Constantes y valores por defecto de la aplicación."""


class AppConfig:
    APP_NAME = "Image Optimizer"
    APP_VERSION = "0.1.0"
    MIN_WIDTH = 1000
    MIN_HEIGHT = 680

    # Defaults de procesamiento
    DEFAULT_QUALITY = 85
    MIN_QUALITY = 1
    MAX_QUALITY = 100

    DEFAULT_RESIZE_PERCENT = 100.0
    DEFAULT_MAX_WIDTH = 1920

    # Formatos soportados
    SUPPORTED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp")

    # UI
    LOG_MAX_LINES = 500
