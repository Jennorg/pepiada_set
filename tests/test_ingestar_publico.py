"""Pruebas del cargador del dataset público de cafetería."""

import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import pandas as pd

from config import settings
from src.limpieza_datos.normalizacion import limpiar_ordenes
from src.utilidades.ingestar_publico import convertir, generar

ITEMS = pd.DataFrame(
    {
        "item_id": ["It008", "It003"],
        "sku": ["HDR-ESP", "HDR-LAT-MD"],
        "item_name": ["Espresso", "Latte"],
        "item_cat": ["Hot Drinks", "Hot Drinks"],
        "item_size": ["N/A", "Medium"],
        "item_price": [2.15, 3.45],
    }
)


class TestConversion(unittest.TestCase):
    def test_filtra_tienda_y_mapea_productos(self):
        publico = pd.DataFrame(
            {
                "transaction_id": [1, 2, 3, 4],
                "transaction_date": ["2023-01-01", "2023-01-01", "2023-01-02", "2023-01-02"],
                "transaction_time": ["07:06:11", "08:00:00", "09:00:00", "10:00:00"],
                "transaction_qty": [2, 1, 3, 1],
                "store_id": [5, 6, 5, 5],  # la tienda 6 se descarta
                "product_id": [37, 38, 38, 999],  # 999 no tiene receta
            }
        )
        ordenes = convertir(publico, ITEMS)

        self.assertEqual(len(ordenes), 2)
        self.assertEqual(list(ordenes["item_id"]), ["It008", "It003"])
        self.assertEqual(list(ordenes["order_id"]), ["PUB-000001", "PUB-000003"])
        self.assertEqual(list(ordenes["row_id"]), [1, 2])
        self.assertEqual(ordenes.loc[0, "created_at"], "2023-01-01 07:06:11")
        self.assertEqual(set(ordenes["in_or_out"]), {"desconocido"})

    def test_generar_lee_xlsx_local(self):
        publico = pd.DataFrame(
            {
                "transaction_id": [10],
                "transaction_date": ["2023-02-01"],
                "transaction_time": ["11:30:00"],
                "transaction_qty": [1],
                "store_id": [5],
                "product_id": [37],
            }
        )
        with TemporaryDirectory() as temporal:
            directorio = Path(temporal)
            ITEMS.to_csv(directorio / "items.csv", index=False)
            ruta_xlsx = directorio / "publico.xlsx"
            publico.to_excel(ruta_xlsx, index=False)

            with patch.object(settings, "RAW_DIR", directorio):
                ruta = generar(ruta_xlsx, directorio)

            self.assertTrue(ruta.exists())
            self.assertEqual(len(pd.read_csv(ruta)), 1)

    def test_limpieza_usa_la_fuente_configurada(self):
        with TemporaryDirectory() as temporal:
            directorio = Path(temporal)
            ITEMS.to_csv(directorio / "items.csv", index=False)
            pd.DataFrame(
                {
                    "row_id": [1],
                    "order_id": ["PUB-000001"],
                    "created_at": ["2023-01-01 07:00:00"],
                    "item_id": ["It008"],
                    "quantity": [2],
                    "cust_name": ["Anonimo"],
                    "in_or_out": ["desconocido"],
                }
            ).to_csv(directorio / "orders_publico.csv", index=False)

            with patch.object(settings, "RAW_DIR", directorio), patch.object(
                settings, "PROCESSED_DIR", directorio
            ), patch.object(settings, "ORDERS_ARCHIVO", "orders_publico.csv"):
                ordenes = limpiar_ordenes()

            self.assertEqual(list(ordenes["sku"]), ["HDR-ESP"])
            self.assertEqual(list(ordenes["canal"]), ["desconocido"])


if __name__ == "__main__":
    unittest.main()
