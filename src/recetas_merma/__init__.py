"""Explosión de materiales (recetas/BOM) y tasa de merma."""

from src.recetas_merma.conversion import convertir_stock
from src.recetas_merma.explosion import calcular_consumo, guardar_resultados
from src.recetas_merma.merma import aplicar_merma, tasa_merma

__all__ = [
    "aplicar_merma",
    "calcular_consumo",
    "convertir_stock",
    "guardar_resultados",
    "tasa_merma",
]
