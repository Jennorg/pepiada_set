"""Pruebas de la etapa de limpieza y validación."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd

from config import settings
from src.limpieza_datos.normalizacion import normalizar_canal
from src.limpieza_datos.validacion import validar_conjuntos


class TestNormalizarCanal(unittest.TestCase):
    def test_valores_sucios(self):
        valores = pd.Series(["in", " out ", "", None, "OUT"])
        self.assertEqual(
            list(normalizar_canal(valores)),
            ["in", "out", "desconocido", "desconocido", "out"],
        )


class TestValidacion(unittest.TestCase):
    def test_detecta_problemas(self):
        conjuntos = {
            "orders_clean.csv": pd.DataFrame(
                {
                    "created_at": pd.to_datetime(["2024-01-01", None]),
                    "quantity": [1, 0],
                    "en_catalogo": [True, False],
                    "canal": ["in", "desconocido"],
                    "row_id": [1, 1],
                }
            ),
            "items_clean.csv": pd.DataFrame(
                {
                    "item_id": ["It001", "It001"],
                    "sku": ["A", "A"],
                    "item_price": [1.0, 0.0],
                }
            ),
            "ingredients_clean.csv": pd.DataFrame(
                {
                    "ing_id": ["ING1"],
                    "ing_meas": ["grams"],
                    "ing_weight": [1000.0],
                    "ing_price": [1.0],
                }
            ),
            "recipe_clean.csv": pd.DataFrame(
                {"sku": ["NO_EXISTE"], "ing_id": ["NO_EXISTE"], "quantity": [0]}
            ),
            "inventory_clean.csv": pd.DataFrame(
                {"ing_id": ["NO_EXISTE"], "quantity": [-1]}
            ),
            "rota_clean.csv": pd.DataFrame({"date": pd.to_datetime(["2024-01-01"])}),
        }

        with TemporaryDirectory() as temporal:
            with patch.object(settings, "OUTPUTS_DIR", Path(temporal)):
                resultado = validar_conjuntos(conjuntos).set_index(
                    ["dataset", "chequeo"]
                )

        self.assertEqual(
            resultado.loc[("orders", "fechas inválidas"), "problemas"], 1
        )
        self.assertEqual(
            resultado.loc[("orders", "item_id sin catálogo"), "problemas"], 1
        )
        self.assertEqual(resultado.loc[("items", "sku duplicado"), "problemas"], 1)
        self.assertEqual(
            resultado.loc[("recipe", "sku sin producto"), "problemas"], 1
        )
        self.assertTrue(resultado["estado"].isin(["OK", "REVISAR"]).all())


if __name__ == "__main__":
    unittest.main()
