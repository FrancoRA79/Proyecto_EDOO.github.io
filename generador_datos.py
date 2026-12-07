"""Generador de datos sintéticos con semilla (RNF-04). No usa datos personales reales.

Uso:  python generador_datos.py [n_ambientes] [semilla] [carpeta]   (n >= 3; por defecto 50, 2026 y "datos")
Crea en la carpeta 'datos': ambientes.csv, conexiones.csv, incidencias.csv,
ocupacion_simulada.csv y LEEME_datos.txt. Con la misma semilla produce los mismos CSV.
"""

import csv
import os
import random
import sys
import time

TIPOS = ["aula", "pasillo", "escalera", "laboratorio"]
PABELLONES = ["A", "B", "C", "D"]


def generar_aristas(n: int, rnd) -> list:
    """Red conectada: cada ambiente i >= 2 se une a uno anterior; luego n//2 conexiones extra."""
    if n < 3:
        raise ValueError("Se necesitan al menos 3 ambientes")
    aristas = set()
    for i in range(2, n + 1):
        aristas.add((rnd.randint(1, i - 1), i))
    objetivo = len(aristas) + n // 2
    while len(aristas) < objetivo:
        u = rnd.randint(1, n)
        v = rnd.randint(1, n)
        if u != v:
            aristas.add((min(u, v), max(u, v)))
    return sorted(aristas)


def escribir_csv(ruta: str, encabezado: list, filas: list) -> None:
    with open(ruta, "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(encabezado)
        escritor.writerows(filas)


def generar(n: int, semilla: int, carpeta: str) -> int:
    """Escribe los CSV y devuelve la cantidad de conexiones generadas."""
    rnd = random.Random(semilla)
    os.makedirs(carpeta, exist_ok=True)

    ambientes = []
    for i in range(1, n + 1):
        if i <= 2:
            ambientes.append([i, "salida", rnd.choice(PABELLONES), 1])   # ambientes 1 y 2: salidas
        else:
            ambientes.append([i, rnd.choice(TIPOS), rnd.choice(PABELLONES), 0])

    conexiones = []
    for u, v in generar_aristas(n, rnd):
        habilitada = 0 if rnd.random() < 0.1 else 1                     # ~10 % bloqueadas
        conexiones.append([u, v, habilitada])

    incidencias = []
    for i in range(1, n // 5 + 1):
        incidencias.append([i, rnd.randint(1, n), rnd.randint(1, 5), i])

    ocupacion = []
    for i in range(1, n + 1):
        ocupacion.append([i, rnd.randint(0, 40)])

    escribir_csv(os.path.join(carpeta, "ambientes.csv"), ["id", "tipo", "pabellon", "es_salida"], ambientes)
    escribir_csv(os.path.join(carpeta, "conexiones.csv"), ["origen", "destino", "habilitada"], conexiones)
    escribir_csv(os.path.join(carpeta, "incidencias.csv"), ["id", "ambiente", "prioridad", "orden"], incidencias)
    escribir_csv(os.path.join(carpeta, "ocupacion_simulada.csv"), ["ambiente", "cantidad"], ocupacion)

    with open(os.path.join(carpeta, "LEEME_datos.txt"), "w", encoding="utf-8") as f:
        f.write("Datos sintéticos del simulador de evacuación (sin datos personales)\n")
        f.write(f"Fecha de generación: {time.strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"Semilla: {semilla}\nAmbientes: {n}\nConexiones: {len(conexiones)}\n")
        f.write("Distribución: tipos y pabellones al azar uniforme; ambientes 1 y 2 son salidas;\n")
        f.write("red conectada (árbol aleatorio + n/2 conexiones extra); ~10 % de conexiones bloqueadas;\n")
        f.write("n/5 incidencias con prioridad 1-5; ocupación 0-40 personas por ambiente.\n")
    return len(conexiones)


if __name__ == "__main__":
    n_ambientes = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    semilla_usada = int(sys.argv[2]) if len(sys.argv) > 2 else 2026
    destino = sys.argv[3] if len(sys.argv) > 3 else "datos"
    total = generar(n_ambientes, semilla_usada, destino)
    print(f"Generados {n_ambientes} ambientes y {total} conexiones en la carpeta '{destino}'.")
