"""Modelos simples de pronóstico de demanda."""

from __future__ import annotations

import numpy as np
import pandas as pd


def promedio_movil(serie: pd.Series, ventana: int = 3) -> float:
    """Promedio de las últimas ``ventana`` observaciones."""
    return float(serie.tail(ventana).mean())


def suavizado_exponencial(serie: pd.Series, alpha: float = 0.5) -> float:
    """Suavizado exponencial simple de un parámetro."""
    nivel = float(serie.iloc[0])
    for observado in serie.iloc[1:]:
        nivel = alpha * float(observado) + (1 - alpha) * nivel
    return nivel


def regresion_lineal(serie: pd.Series) -> float:
    """Tendencia lineal proyectada al siguiente día."""
    valores = serie.to_numpy(dtype=float)
    if len(valores) < 2:
        return float(valores[0])
    x = np.arange(len(valores), dtype=float)
    pendiente, intercepto = np.polyfit(x, valores, 1)
    return float(pendiente * len(valores) + intercepto)
