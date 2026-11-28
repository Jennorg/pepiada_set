"""Punto de entrada de la aplicación de escritorio.

Uso normal: doble clic en ``PepiadaReportes.exe`` (o ``python app.py``).
Modo silencioso: ``PepiadaReportes.exe --generar`` regenera los reportes
y se cierra, útil para programarlo con el Programador de tareas.
"""

import sys

from src.generador_reportes import generar_reportes
from src.interfaz.app_ui import main

if __name__ == "__main__":
    if "--generar" in sys.argv:
        generar_reportes()
    else:
        main()
