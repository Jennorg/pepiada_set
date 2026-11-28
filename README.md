# Herramienta de Análisis de Demanda y Optimización de Inventario

Herramienta de análisis de datos para pequeños comercios (restaurantes, panaderías, cafeterías, talleres o microempresas manufactureras) orientada a predecir la demanda futura y calcular la cantidad óptima de materia prima a adquirir, reduciendo tanto el desabastecimiento como el desperdicio por sobrecompra.

## Estructura del Proyecto

```text
pepiada_set/
├── config/                  # Configuraciones globales (parámetros de inventario, rutas, .env)
├── data/
│   ├── raw/                 # Datos crudos originales (ventas, compras, almacén, recetas/BOM)
│   ├── processed/           # Datos limpios, estandarizados y estructurados
│   └── outputs/             # Resultados generados (proyecciones, alertas, órdenes sugeridas)
├── notebooks/               # Notebooks para exploración (EDA), tendencias y estacionalidad
├── reports/                 # Reportes automatizados generados por ciclo de compra
├── src/
│   ├── limpieza_datos/      # Limpieza, estandarización y validación de registros históricos
│   ├── recetas_merma/       # Explosión de materiales (recetas) y tasa de merma
│   ├── pronosticos/         # Modelos de pronóstico de demanda (promedios, suavizamiento, regresión)
│   ├── inventario_alertas/  # Punto de reorden, stock de seguridad, lead time y caducidad
│   ├── generador_reportes/  # Generación de reportes y cantidades sugeridas de compra
│   └── utilidades/          # Utilidades compartidas (conversión de unidades, I/O, helpers)
├── tests/                   # Pruebas unitarias y de validación de cálculos
├── codigo.py                # Script prototipo inicial de exploración CSV
├── prototipo.csv            # Dataset prototipo inicial
└── requirements.txt         # Dependencias del entorno Python
```

## Uso rápido

```powershell
# Entorno
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Prototipo de consola
python codigo.py

# Generar las gráficas en reports/ y los CSV derivados en data/outputs/
python -m src.generador_reportes

# Pruebas unitarias
python -m unittest discover -s tests -v
```

Los PNG de `reports/` y los CSV de `data/processed/` y `data/outputs/` se ignoran en Git por ser artefactos derivados.

Los pronósticos usan **únicamente** `data/raw/orders.csv` (la cafetería). Se comparan promedio móvil, suavizado exponencial y regresión lineal mediante backtesting temporal, y se guarda el modelo con menor MAE por serie en `data/outputs/pronostico.csv` (detalle de todos los modelos en `metricas_modelos.csv`). Como solo hay 6 días de ventas, las cifras son orientativas hasta cargar más histórico.

## Mapeo de Actividades

1. **Limpieza y estandarización (`src/limpieza_datos/`):** Normalización de fechas, unidades de medida (kg, litros, unidades), catálogos de productos/insumos y movimientos de almacén desde `data/raw/` hacia `data/processed/`.
2. **Explosión de materiales y merma (`src/recetas_merma/`):** Vinculación de ventas de productos terminados con el consumo proporcional de materias primas mediante recetas (BOM) ajustado por la tasa histórica de merma/desperdicio.
3. **Análisis y pronóstico de demanda (`notebooks/`, `src/pronosticos/`):** Estudio de tendencias y estacionalidad; aplicación de promedios móviles, suavizamiento exponencial o regresión para estimar consumo futuro.
4. **Control de inventario y alertas (`src/inventario_alertas/`):** Cálculo de stock de seguridad y punto de reorden según *lead time* de proveedores, existencias actuales y alertas de insumos críticos o próximos a vencer.
5. **Reportes automatizados (`src/generador_reportes/`, `reports/`):** Generación de reportes con las cantidades exactas de materia prima sugeridas para cada ciclo de compra.

## Pendiente

- **Fase 4 — `src/inventario_alertas/` (sin implementar):** stock de seguridad, punto de reorden, *lead time*, caducidad y alertas. Requiere datos que hoy no están en los CSV: `lead_time_dias`, `caducidad_dias`, `lote_minimo`, `proveedor` y fechas de lote. Queda por decidir si se añaden como columnas a `ingredients.csv`/`inventory.csv` o como parámetros en `config/settings.py`.
- **Fase 5 — orden de compra sugerida:** `data/outputs/orden_compra.csv` y su gráfico, con `max(0, objetivo − stock)` redondeado a lote mínimo.
- **Fase 6 — notebooks de EDA:** tendencias y estacionalidad semanal en `notebooks/`.
