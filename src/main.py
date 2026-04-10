import sys
import os


def main():
    # Cuando se ejecuta como bundle PyInstaller, el sys.path puede no incluir
    # el directorio del ejecutable. Esto asegura que los imports funcionen.
    if getattr(sys, 'frozen', False):
        # Running as PyInstaller bundle
        bundle_dir = sys._MEIPASS
        if bundle_dir not in sys.path:
            sys.path.insert(0, bundle_dir)

    from src.app import run
    run()


if __name__ == "__main__":
    main()
