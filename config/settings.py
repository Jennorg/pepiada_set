"""Rutas y parámetros globales del proyecto."""

import sys
from pathlib import Path

if getattr(sys, "frozen", False):
    # Al ejecutar el .exe, los datos y reports/ viven junto al ejecutable.
    ROOT_DIR = Path(sys.executable).resolve().parent
else:
    ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUTS_DIR = DATA_DIR / "outputs"

REPORTS_DIR = ROOT_DIR / "reports"
NOTEBOOKS_DIR = ROOT_DIR / "notebooks"

FIGURE_SIZE = (12, 6)
DPI = 150

# Las carpetas de salida pueden no existir en un clone nuevo.
for _directorio in (PROCESSED_DIR, OUTPUTS_DIR, REPORTS_DIR, NOTEBOOKS_DIR):
    _directorio.mkdir(parents=True, exist_ok=True)
