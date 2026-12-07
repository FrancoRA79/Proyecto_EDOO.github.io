"""Experimentos EXP-01, EXP-02 y EXP-03 (E4). Solo para medir; no forma parte del simulador.

Ejecutar:  python experimentos.py
Procedimiento: datos con semilla fija, 1 calentamiento, 10 repeticiones medidas con
time.perf_counter (mediana, mínimo y máximo) y memoria pico con tracemalloc (medida
aparte, porque tracemalloc hace más lento el programa).
Escribe: resultados/resultados_experimentos.csv y resultados/entorno.txt
"""

from __future__ import annotations

import csv
import os
import platform
import random
import sys
import time
import tracemalloc
from typing import Callable

from cola import ColaIncidencias
from grafo import GrafoCampus
from heap import HeapAsistencia
from indice_ambientes import IndiceAmbientes
from modelos import Ambiente, Incidencia
from generador_datos import generar_aristas

SEMILLA = 2026
REPETICIONES = 10


def medir(construir: Callable, operar: Callable) -> tuple:
    """Devuelve (mediana_s, minimo_s, maximo_s, memoria_pico_kb)."""
    estado = construir()
    operar(estado)                                   # calentamiento
    tiempos = []
    for _ in range(REPETICIONES):
        t0 = time.perf_counter()
        operar(estado)
        tiempos.append(time.perf_counter() - t0)
    tiempos.sort()
    mitad = len(tiempos) // 2
    if len(tiempos) % 2 == 0:
        mediana = (tiempos[mitad - 1] + tiempos[mitad]) / 2
    else:
        mediana = tiempos[mitad]
    tracemalloc.start()                              # memoria: construir + operar una vez
    estado = construir()
    operar(estado)
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return mediana, tiempos[0], tiempos[-1], pico / 1024


# ---------------------------------------------------------------- EXP-01
class GrafoMatriz:
    """Alternativa equivalente: matriz de adyacencia n x n (vértices 0 .. n-1)."""

    def __init__(self, n: int) -> None:
        self.n = n
        self.m = [[0] * n for _ in range(n)]

    def agregar_arista(self, u: int, v: int) -> None:
        self.m[u][v] = 1
        self.m[v][u] = 1

    def bfs(self, inicio: int) -> list:
        cola = ColaIncidencias()
        cola.encolar(inicio)
        descubiertos = {inicio}
        recorrido = []
        while not cola.esta_vacia():
            actual = cola.desencolar()
            recorrido.append(actual)
            fila = self.m[actual]
            for v in range(self.n):                  # recorre toda la fila: O(V) por vértice
                if fila[v] == 1 and v not in descubiertos:
                    descubiertos.add(v)
                    cola.encolar(v)
        return recorrido


def exp01(n: int) -> list:
    aristas = generar_aristas(n, random.Random(SEMILLA + n))

    def construir_lista() -> GrafoCampus:
        g = GrafoCampus()
        for v in range(1, n + 1):
            g.agregar_vertice(v)
        for u, v in aristas:
            g.agregar_arista(u, v, "pasillo")
        return g

    def construir_matriz() -> GrafoMatriz:
        g = GrafoMatriz(n)
        for u, v in aristas:
            g.agregar_arista(u - 1, v - 1)
        return g

    # ambas alternativas deben dar el mismo recorrido
    if [x + 1 for x in construir_matriz().bfs(0)] != construir_lista().bfs(1):
        raise RuntimeError("BFS con lista y con matriz no coinciden")
    return [
        ("lista de adyacencia", construir_lista, lambda g: g.bfs(1)),
        ("matriz de adyacencia", construir_matriz, lambda g: g.bfs(0)),
    ]


# ---------------------------------------------------------------- EXP-02
def buscar_en_lista(lista: list, codigo: int) -> Ambiente | None:
    for ambiente in lista:
        if ambiente.codigo == codigo:
            return ambiente
    return None


def exp02(n: int) -> list:
    rnd = random.Random(SEMILLA + n)
    codigos = rnd.sample(range(1, 10 * n + 1), n)
    buscados = []
    for _ in range(200):
        buscados.append(rnd.choice(codigos))

    def construir_hash() -> IndiceAmbientes:
        indice = IndiceAmbientes(n)                  # capacidad inicial n; rehash si n/m > 0.75
        for c in codigos:
            indice.insertar(Ambiente(c, "aula", "A"))
        return indice

    def construir_lista() -> list:
        lista = []
        for c in codigos:
            lista.append(Ambiente(c, "aula", "A"))
        return lista

    def operar_hash(indice: IndiceAmbientes) -> None:
        for c in buscados:
            indice.buscar(c)

    def operar_lista(lista: list) -> None:
        for c in buscados:
            buscar_en_lista(lista, c)

    indice = construir_hash()
    lista = construir_lista()
    for c in buscados:
        if indice.buscar(c) is None or buscar_en_lista(lista, c) is None:
            raise RuntimeError("Una búsqueda no encontró un código existente")
    return [
        ("tabla hash (m inicial = n, con rehash)", construir_hash, operar_hash),
        ("búsqueda lineal en lista", construir_lista, operar_lista),
    ]


# ---------------------------------------------------------------- EXP-03
def exp03(n: int, k: int = 50) -> list:
    """Atender las k incidencias más críticas entre n pendientes."""
    rnd = random.Random(SEMILLA + n)
    datos = []
    for i in range(1, n + 1):
        datos.append(Incidencia(i, 1, rnd.randint(1, 5)))

    def con_heap(incidencias: list) -> list:
        heap = HeapAsistencia()
        for x in incidencias:
            heap.insertar(x)
        atendidas = []
        for _ in range(k):
            atendidas.append(heap.extraer().orden)
        return atendidas

    def con_barrido(incidencias: list) -> list:
        pendientes = list(incidencias)
        atendidas = []
        for _ in range(k):
            mejor = 0
            for i in range(1, len(pendientes)):
                if pendientes[i].clave() < pendientes[mejor].clave():
                    mejor = i
            atendidas.append(pendientes.pop(mejor).orden)
        return atendidas

    if con_heap(datos) != con_barrido(datos):
        raise RuntimeError("Heap y barrido lineal atienden en distinto orden")
    return [
        ("min-heap (construir + extraer k)", lambda: datos, con_heap),
        ("barrido lineal (k veces)", lambda: datos, con_barrido),
    ]


# ---------------------------------------------------------------- principal
def main() -> None:
    os.makedirs("resultados", exist_ok=True)
    plan = [
        ("EXP-01", exp01, [50, 150, 300]),
        ("EXP-02", exp02, [100, 1000, 10000]),
        ("EXP-03", exp03, [100, 1000, 10000]),
    ]
    filas = []
    print(f"{'EXP':7}{'n':>7}  {'alternativa':36}{'mediana':>13}{'mín':>13}{'máx':>13}{'pico KB':>11}")
    for nombre, funcion, tamanos in plan:
        for n in tamanos:
            for alternativa, construir, operar in funcion(n):
                mediana, minimo, maximo, kb = medir(construir, operar)
                filas.append([nombre, n, alternativa, f"{mediana:.9f}", f"{minimo:.9f}", f"{maximo:.9f}", f"{kb:.1f}"])
                print(f"{nombre:7}{n:>7}  {alternativa:36}{mediana * 1000:>10.4f} ms{minimo * 1000:>10.4f} ms{maximo * 1000:>10.4f} ms{kb:>11.1f}")

    with open(os.path.join("resultados", "resultados_experimentos.csv"), "w", newline="", encoding="utf-8") as f:
        escritor = csv.writer(f)
        escritor.writerow(["experimento", "n", "alternativa", "mediana_s", "minimo_s", "maximo_s", "memoria_pico_kb"])
        escritor.writerows(filas)

    with open(os.path.join("resultados", "entorno.txt"), "w", encoding="utf-8") as f:
        f.write(f"Fecha: {time.strftime('%Y-%m-%d %H:%M')}\n")
        f.write(f"Python: {sys.version}\n")
        f.write(f"Sistema: {platform.platform()}\n")
        f.write(f"Procesador: {platform.processor()}\n")
        f.write(f"Semilla: {SEMILLA} (+ n en cada tamaño)\n")
        f.write(f"Repeticiones: {REPETICIONES} (más 1 de calentamiento)\n")
    print("\nResultados guardados en la carpeta 'resultados'.")


if __name__ == "__main__":
    main()
