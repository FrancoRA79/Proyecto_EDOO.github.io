"""Carga un campus desde los CSV del generador usando el SimuladorEvacuacion."""

import csv
import os


def cargar_desde_csv(sim, carpeta: str) -> None:
    """Las filas con datos inválidos no detienen la carga: se anotan como entrada inválida."""
    with open(os.path.join(carpeta, "ambientes.csv"), newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            try:
                sim.registrar_ambiente(int(fila["id"]), fila["tipo"], fila["pabellon"], fila["es_salida"] == "1")
            except ValueError:
                sim.registrar_entrada_invalida(str(fila))

    with open(os.path.join(carpeta, "conexiones.csv"), newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            try:
                origen = int(fila["origen"])
                destino = int(fila["destino"])
            except ValueError:
                sim.registrar_entrada_invalida(str(fila))
                continue
            if sim.registrar_conexion(origen, destino, "pasillo") and fila["habilitada"] == "0":
                sim.bloquear_conexion(origen, destino)

    with open(os.path.join(carpeta, "ocupacion_simulada.csv"), newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            try:
                sim.registrar_personas(int(fila["ambiente"]), int(fila["cantidad"]))
            except ValueError:
                sim.registrar_entrada_invalida(str(fila))

    with open(os.path.join(carpeta, "incidencias.csv"), newline="", encoding="utf-8") as f:
        for fila in csv.DictReader(f):
            try:
                sim.reportar_incidencia(int(fila["ambiente"]), int(fila["prioridad"]))
            except ValueError:
                sim.registrar_entrada_invalida(str(fila))
