"""Normalización básica de los datos crudos hacia ``data/processed``.

Etapa 1 del README: fechas, unidades, catálogos y consistencia de los pedidos.
"""

import pandas as pd

from config import settings
from src.utilidades.io import cargar_csv, guardar_csv


def limpiar_ordenes() -> pd.DataFrame:
    """Estandariza ``orders.csv`` y lo enriquece con el catálogo de productos."""
    ordenes = cargar_csv("orders.csv")
    items = cargar_csv("items.csv")

    ordenes["created_at"] = pd.to_datetime(ordenes["created_at"], errors="coerce")
    ordenes["fecha"] = ordenes["created_at"].dt.date

    # El CSV crudo tiene valores vacíos y con espacios en in_or_out.
    canal = ordenes["in_or_out"].fillna("").astype(str).str.strip().str.lower()
    ordenes["canal"] = canal.replace({"": "desconocido"})

    ordenes = ordenes.merge(
        items[["item_id", "sku", "item_name", "item_cat", "item_size", "item_price"]],
        on="item_id",
        how="left",
        indicator=True,
    )
    ordenes["en_catalogo"] = ordenes["_merge"] == "both"
    ordenes = ordenes.drop(columns="_merge")
    ordenes["producto"] = ordenes["item_name"].fillna(ordenes["item_id"])
    ordenes["categoria"] = ordenes["item_cat"].fillna("Sin categoría")
    ordenes["quantity"] = (
        pd.to_numeric(ordenes["quantity"], errors="coerce").fillna(0).astype(int)
    )

    guardar_csv(ordenes, "orders_clean.csv", settings.PROCESSED_DIR)
    return ordenes


def preparar_datos() -> dict[str, pd.DataFrame]:
    """Deja todas las tablas normalizadas en ``data/processed``."""
    ordenes = limpiar_ordenes()
    items = cargar_csv("items.csv")
    ingredientes = cargar_csv("ingredients.csv")
    # Las recetas se enlazan por SKU, no por item_id.
    recetas = cargar_csv("recipe.csv").rename(columns={"recipe_id": "sku"})
    inventario = cargar_csv("inventory.csv")
    rota = cargar_csv("rota.csv")
    rota["date"] = pd.to_datetime(rota["date"], errors="coerce")

    conjuntos = {
        "orders_clean.csv": ordenes,
        "items_clean.csv": items,
        "ingredients_clean.csv": ingredientes,
        "recipe_clean.csv": recetas,
        "inventory_clean.csv": inventario,
        "rota_clean.csv": rota,
    }
    for nombre, datos in conjuntos.items():
        guardar_csv(datos, nombre, settings.PROCESSED_DIR)
    return conjuntos
