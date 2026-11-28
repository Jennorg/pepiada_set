"""Evaluación temporal de los modelos de pronóstico."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd


def metricas(reales: list[float], predicciones: list[float]) -> dict[str, float]:
    """MAE y RMSE. Se evita MAPE porque la demanda puede ser cero."""
    reales = np.asarray(reales, dtype=float)
    predicciones = np.asarray(predicciones, dtype=float)
    error = predicciones - reales
    return {
        "mae": float(np.mean(np.abs(error))),
        "rmse": float(np.sqrt(np.mean(error**2))),
    }


def backtesting(
    serie: pd.Series,
    modelo: Callable[..., float],
    puntos: int = 2,
    **parametros: object,
) -> dict[str, float]:
    """Entrena con los días anteriores y evalúa los ``puntos`` finales."""
    if len(serie) < 3:
        return {"mae": float("nan"), "rmse": float("nan")}

    puntos = min(puntos, len(serie) - 1)
    reales: list[float] = []
    predicciones: list[float] = []
    for indice in range(len(serie) - puntos, len(serie)):
        predicciones.append(modelo(serie.iloc[:indice], **parametros))
        reales.append(float(serie.iloc[indice]))
    return metricas(reales, predicciones)
