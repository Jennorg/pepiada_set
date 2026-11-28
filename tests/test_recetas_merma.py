"""Pruebas de conversión, merma y explosión de materiales."""

import unittest
from unittest.mock import patch

import pandas as pd

from config import settings
from src.recetas_merma import (
    aplicar_merma,
    calcular_consumo,
    convertir_stock,
    tasa_merma,
)


class TestConversion(unittest.TestCase):
    def test_paquetes_a_unidad_base(self):
        inventario = pd.DataFrame({"ing_id": ["ING1"], "quantity": [4]})
        ingredientes = pd.DataFrame(
            {
                "ing_id": ["ING1"],
                "ing_name": ["Café"],
                "ing_meas": ["grams"],
                "ing_weight": [1000.0],
            }
        )

        stock = convertir_stock(inventario, ingredientes)
        self.assertEqual(stock.loc[0, "stock_base"], 4000.0)
        self.assertEqual(stock.loc[0, "unidad"], "grams")

        sin_paquetes = convertir_stock(inventario, ingredientes, en_paquetes=False)
        self.assertEqual(sin_paquetes.loc[0, "stock_base"], 4)


class TestMerma(unittest.TestCase):
    def test_merma_por_defecto_y_por_ingrediente(self):
        consumo = pd.DataFrame(
            {"ing_id": ["ING1", "ING2"], "consumo": [100.0, 100.0]}
        )
        with patch.object(settings, "MERMA_DEFAULT", 0.05), patch.object(
            settings, "MERMA_POR_INGREDIENTE", {"ING2": 0.10}
        ):
            resultado = aplicar_merma(consumo)

        self.assertAlmostEqual(resultado.loc[0, "consumo_ajustado"], 105.0)
        self.assertAlmostEqual(resultado.loc[1, "consumo_ajustado"], 110.0)
        self.assertEqual(tasa_merma("ING1"), settings.MERMA_DEFAULT)


class TestExplosion(unittest.TestCase):
    def test_consumo_teorico_y_ajustado(self):
        ordenes = pd.DataFrame({"sku": ["A", "A"], "quantity": [1, 1]})
        recetas = pd.DataFrame(
            {"sku": ["A"], "ing_id": ["ING1"], "quantity": [8]}
        )
        ingredientes = pd.DataFrame(
            {"ing_id": ["ING1"], "ing_name": ["Café"], "ing_meas": ["grams"]}
        )

        with patch.object(settings, "MERMA_DEFAULT", 0.05), patch.object(
            settings, "MERMA_POR_INGREDIENTE", {}
        ):
            consumo = calcular_consumo(ordenes, recetas, ingredientes)

        fila = consumo[consumo["ing_id"] == "ING1"].iloc[0]
        self.assertAlmostEqual(fila["consumo_teorico"], 16.0)
        self.assertAlmostEqual(fila["consumo_ajustado"], 16.8)
        self.assertEqual(fila["unidad"], "grams")


if __name__ == "__main__":
    unittest.main()
