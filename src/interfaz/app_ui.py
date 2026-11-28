"""Ventana Tkinter para generar y visualizar los reportes sin terminal."""

from __future__ import annotations

import os
import queue
import subprocess
import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import ttk

from PIL import Image, ImageTk

from config import settings
from src.generador_reportes import generar_reportes

MAX_ANCHO = 900
MAX_ALTO = 470


class AplicacionReportes(tk.Tk):
    """Genera los reportes y permite verlos con doble clic en el .exe."""

    def __init__(self) -> None:
        super().__init__()
        self.title("Pepiada · Generador de reportes")
        self.geometry("1040x680")
        self.minsize(820, 520)

        self._cola: queue.Queue[tuple[str, object]] = queue.Queue()
        self._generando = False
        self._rutas: dict[str, Path] = {}
        self._imagen: ImageTk.PhotoImage | None = None

        self._construir_interfaz()
        self.after(100, self._procesar_cola)
        self._cargar_reportes_existentes()

    def _construir_interfaz(self) -> None:
        principal = ttk.Frame(self, padding=12)
        principal.pack(fill=tk.BOTH, expand=True)

        ttk.Label(
            principal,
            text="Análisis de demanda e inventario · Reportes básicos",
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor=tk.W)
        ttk.Label(
            principal,
            text=(
                "Los datos se leen de data/raw, se normalizan en data/processed "
                "y las imágenes se guardan en reports/."
            ),
        ).pack(anchor=tk.W, pady=(4, 10))

        barra = ttk.Frame(principal)
        barra.pack(fill=tk.X)
        self.boton_generar = ttk.Button(
            barra, text="Generar reportes", command=self._generar
        )
        self.boton_generar.pack(side=tk.LEFT)
        ttk.Button(
            barra, text="Abrir carpeta reports", command=self._abrir_reports
        ).pack(side=tk.LEFT, padx=8)
        ttk.Button(barra, text="Salir", command=self.destroy).pack(side=tk.RIGHT)

        paneles = ttk.PanedWindow(principal, orient=tk.HORIZONTAL)
        paneles.pack(fill=tk.BOTH, expand=True, pady=(10, 6))

        izquierda = ttk.Frame(paneles, width=250)
        ttk.Label(
            izquierda, text="Reportes", font=("Segoe UI", 10, "bold")
        ).pack(anchor=tk.W)
        self.lista = tk.Listbox(izquierda, activestyle="dotbox")
        desplazamiento = ttk.Scrollbar(
            izquierda, orient=tk.VERTICAL, command=self.lista.yview
        )
        self.lista.config(yscrollcommand=desplazamiento.set)
        self.lista.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        desplazamiento.pack(side=tk.RIGHT, fill=tk.Y)
        self.lista.bind("<<ListboxSelect>>", self._al_seleccionar)

        derecha = ttk.Frame(paneles)
        self.etiqueta_imagen = ttk.Label(
            derecha, anchor=tk.CENTER, background="white"
        )
        self.etiqueta_imagen.pack(fill=tk.BOTH, expand=True)

        paneles.add(izquierda, weight=0)
        paneles.add(derecha, weight=1)

        self.estado = tk.StringVar(value="Listo.")
        ttk.Label(principal, textvariable=self.estado, foreground="#555555").pack(
            anchor=tk.W
        )

    def _cargar_reportes_existentes(self) -> None:
        rutas = sorted(settings.REPORTS_DIR.glob("*.png"))
        if not rutas:
            self.estado.set("Aún no hay reportes. Pulsa 'Generar reportes'.")
            return
        self._actualizar_lista(rutas)
        self._mostrar_imagen(rutas[0])
        self.estado.set(f"{len(rutas)} reportes disponibles en reports/.")

    def _actualizar_lista(self, rutas: list[Path]) -> None:
        self.lista.delete(0, tk.END)
        self._rutas = {ruta.name: ruta for ruta in rutas}
        for nombre in self._rutas:
            self.lista.insert(tk.END, nombre)

    def _al_seleccionar(self, _evento: tk.Event) -> None:
        seleccion = self.lista.curselection()
        if not seleccion:
            return
        nombre = self.lista.get(seleccion[0])
        self._mostrar_imagen(self._rutas[nombre])

    def _mostrar_imagen(self, ruta: Path) -> None:
        with Image.open(ruta) as imagen:
            imagen.thumbnail((MAX_ANCHO, MAX_ALTO), Image.Resampling.LANCZOS)
            self._imagen = ImageTk.PhotoImage(imagen.copy())
        self.etiqueta_imagen.config(image=self._imagen, text="")

    def _generar(self) -> None:
        if self._generando:
            return
        self._generando = True
        self.boton_generar.config(state=tk.DISABLED)
        self.estado.set("Generando reportes... por favor espera.")
        threading.Thread(target=self._generar_en_hilo, daemon=True).start()

    def _generar_en_hilo(self) -> None:
        try:
            rutas = generar_reportes()
        except Exception as error:  # se muestra en la interfaz
            self._cola.put(("error", error))
        else:
            self._cola.put(("ok", rutas))

    def _procesar_cola(self) -> None:
        try:
            tipo, datos = self._cola.get_nowait()
        except queue.Empty:
            pass
        else:
            if tipo == "ok":
                rutas = list(datos)
                self._actualizar_lista(rutas)
                if rutas:
                    self._mostrar_imagen(rutas[0])
                self.estado.set(f"Generados {len(rutas)} reportes en reports/.")
            else:
                self.estado.set(f"Error: {datos}")
            self._generando = False
            self.boton_generar.config(state=tk.NORMAL)
        self.after(100, self._procesar_cola)

    def _abrir_reports(self) -> None:
        ruta = str(settings.REPORTS_DIR)
        if sys.platform == "win32":
            os.startfile(ruta)
        elif sys.platform == "darwin":
            subprocess.run(["open", ruta], check=False)
        else:
            subprocess.run(["xdg-open", ruta], check=False)


def main() -> None:
    """Inicia la aplicación."""
    aplicacion = AplicacionReportes()
    aplicacion.mainloop()
