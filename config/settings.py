"""Rutas y parámetros globales del proyecto."""

from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = ROOT_DIR / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
OUTPUTS_DIR = DATA_DIR / "outputs"

REPORTS_DIR = ROOT_DIR / "reports"
NOTEBOOKS_DIR = ROOT_DIR / "notebooks"

FIGURE_SIZE = (12, 6)
DPI = 150

# Suposición de negocio: inventory.quantity cuenta paquetes y
# ingredients.ing_weight es el tamaño de cada paquete en su unidad.
STOCK_EN_PAQUETES = True

# Merma aplicada al consumo teórico (5% por defecto).
# Ajustar por ingrediente cuando haya datos reales de desperdicio.
MERMA_DEFAULT = 0.05
MERMA_POR_INGREDIENTE: dict[str, float] = {}

# Las carpetas de salida pueden no existir en un clone nuevo.
for _directorio in (PROCESSED_DIR, OUTPUTS_DIR, REPORTS_DIR, NOTEBOOKS_DIR):
    _directorio.mkdir(parents=True, exist_ok=True)
