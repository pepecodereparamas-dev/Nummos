# -*- mode: python ; coding: utf-8 -*-
# Spec de PyInstaller para Nummos, en modo --onedir (recomendado para proyectos grandes)
#
# Uso:
#   pyinstaller nummos.spec
#
# Genera: dist/Nummos/  (carpeta con el .exe y todas las dependencias)

import sys
from pathlib import Path

block_cipher = None

ENTRY_POINT = "main.py"

# Carpeta de recursos (iconos PNG + nummos_icon.ico + texts.py) que se lee
# en tiempo de ejecución. Se copia completa dentro del build.
DATAS = [
    ("front/assets", "front/assets"),
]

# PySide6 a veces no detecta automáticamente todos los plugins/módulos.
# Estos son los hidden imports más comunes que suelen faltar.
# NOTA: si al probar el .exe ves "ModuleNotFoundError: No module named 'X'",
# añade X aquí y vuelve a correr "pyinstaller nummos.spec" (es normal, pasa
# sobre todo con librerías de PDF como reportlab/fpdf2 y con sqlalchemy).
HIDDEN_IMPORTS = [
    "PySide6.QtCore",
    "PySide6.QtGui",
    "PySide6.QtWidgets",
    "PySide6.QtSvg",        # iconos SVG, si los usas
    "PySide6.QtPrintSupport",  # frecuente si export_pdf usa QPrinter/QPdfWriter
    "sqlalchemy",            # models.py / engine_db.py probablemente usan SQLAlchemy
    "sqlalchemy.sql.default_comparator",  # hidden import clásico que falta con SQLAlchemy
    "reportlab.graphics.barcode",  # reportlab carga algunos submódulos de forma dinámica
    "reportlab.pdfbase._fontdata",
]

a = Analysis(
    [ENTRY_POINT],
    pathex=[str(Path(".").resolve())],
    binaries=[],
    datas=DATAS,
    hiddenimports=HIDDEN_IMPORTS,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,   # necesario para --onedir
    name="Nummos",
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,           # False = sin ventana de consola negra detrás (app de escritorio)
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon="front/assets/icons/nummos_icon.ico",
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="Nummos",   # esto crea dist/Nummos/
)
