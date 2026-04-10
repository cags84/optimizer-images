# PyInstaller hook para pyvips
# Asegura que los binarios de libvips y los módulos cffi sean incluidos

from PyInstaller.utils.hooks import collect_dynamic_libs, collect_data_files, collect_submodules

# Incluir todos los submódulos de pyvips
hiddenimports = collect_submodules('pyvips')

# Incluir archivos de datos del paquete pyvips
datas = collect_data_files('pyvips')

# Intentar recopilar libs dinámicas (puede no encontrar nada si no están en pyvips/)
binaries = collect_dynamic_libs('pyvips')
