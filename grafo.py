"""TAD Grafo con diccionario de vecinos (Sesión 11).

Representación interna (encapsulada):
    self.__ady = { u: { v: Conexion, ... }, ... }
No usa nodos ni punteros: cada vértice es una clave del diccionario.
En un grafo no dirigido, u->v y v->u comparten LA MISMA Conexion, así que
bloquear una dirección bloquea la otra (no pueden quedar inconsistentes).

Contrato:
    agregar_vertice(v)       error si ya existe.
    agregar_arista(u, v, t)  error si falta un extremo, si u == v o si ya existe.
    bloquear / habilitar     cambian Conexion.habilitada; NO borran vértices ni aristas.
    vecinos(v)               solo los vecinos por conexiones habilitadas, en orden ascendente.
    bfs(inicio)              recorrido por niveles con cola.             O(V + E)
    dfs(inicio)              recorrido en profundidad RECURSIVO.         O(V + E)
    componentes()            grupos de vértices conectados (con DFS).    O(V + E)
    camino_minimo(i, dests)  ruta con menos conexiones usando BFS.       O(V + E)

Tipos nativos auxiliares (no son TAD evaluados): dict y set para vecinos y descubiertos,
list para rutas y sorted() para el orden determinista. Los TAD del grafo y de la cola son propios.

Invariantes:
    - Toda arista une dos vértices que existen.
    - En un grafo no dirigido: v está en __ady[u] si y solo si u está en __ady[v].
    - No hay aristas paralelas.
"""

from __future__ import annotations

from cola import ColaIncidencias
from modelos import Conexion


class GrafoCampus:
    def __init__(self, dirigido: bool = False) -> None:
        self.__dirigido = dirigido
        self.__ady = {}

    # ---------- construcción ----------
    def agregar_vertice(self, v: int) -> None:
        if v in self.__ady:
            raise ValueError(f"Vértice repetido: {v}")
        self.__ady[v] = {}

    def agregar_arista(self, u: int, v: int, tipo: str) -> None:
        if u not in self.__ady or v not in self.__ady:
            raise KeyError("Vértice inexistente")
        if u == v:
            raise ValueError("Un ambiente no puede conectarse consigo mismo")
        if v in self.__ady[u]:
            raise ValueError(f"La conexión {u} - {v} ya existe")
        conexion = Conexion(u, v, tipo)      # puede lanzar ValueError si el tipo es inválido
        self.__ady[u][v] = conexion
        if not self.__dirigido:
            self.__ady[v][u] = conexion      # la misma conexión en sentido inverso

    # ---------- consultas ----------
    def existe_vertice(self, v: int) -> bool:
        return v in self.__ady

    def vertices(self) -> list:
        return sorted(self.__ady)

    def obtener_conexion(self, u: int, v: int) -> Conexion:
        if u not in self.__ady or v not in self.__ady[u]:
            raise ValueError(f"No existe la conexión {u} - {v}")
        return self.__ady[u][v]

    def vecinos(self, v: int) -> list:
        """Vecinos alcanzables por conexiones HABILITADAS, en orden ascendente."""
        resultado = []
        for w in sorted(self.__ady[v]):
            if self.__ady[v][w].habilitada:
                resultado.append(w)
        return resultado

    def contar_conexiones(self) -> tuple:
        """Devuelve (total, habilitadas, bloqueadas). En no dirigidos cuenta cada conexión una vez."""
        total = 0
        habilitadas = 0
        for u in self.__ady:
            for w in self.__ady[u]:
                if self.__dirigido or u < w:
                    total += 1
                    if self.__ady[u][w].habilitada:
                        habilitadas += 1
        return total, habilitadas, total - habilitadas

    # ---------- bloqueo (no borra nada) ----------
    def bloquear(self, u: int, v: int) -> None:
        conexion = self.obtener_conexion(u, v)
        if not conexion.habilitada:
            raise ValueError(f"La conexión {u} - {v} ya estaba bloqueada")
        conexion.habilitada = False

    def habilitar(self, u: int, v: int) -> None:
        conexion = self.obtener_conexion(u, v)
        if conexion.habilitada:
            raise ValueError(f"La conexión {u} - {v} ya estaba habilitada")
        conexion.habilitada = True

    # ---------- recorridos ----------
    def __validar(self, v: int) -> None:
        if v not in self.__ady:
            raise KeyError("Vértice inexistente")

    def bfs(self, inicio: int) -> list:
        """Búsqueda en anchura: desencolar -> procesar -> descubrir vecinos -> encolar."""
        self.__validar(inicio)
        cola = ColaIncidencias()
        cola.encolar(inicio)
        descubiertos = {inicio}
        recorrido = []
        while not cola.esta_vacia():
            actual = cola.desencolar()
            recorrido.append(actual)
            for vecino in self.vecinos(actual):
                if vecino not in descubiertos:
                    descubiertos.add(vecino)      # se marca al ENCOLAR
                    cola.encolar(vecino)
        return recorrido

    def dfs(self, inicio: int) -> list:
        """Búsqueda en profundidad RECURSIVA: explora una rama y retrocede."""
        self.__validar(inicio)
        visitados = set()
        recorrido = []

        def explorar(actual: int) -> None:
            visitados.add(actual)
            recorrido.append(actual)
            for v in self.vecinos(actual):
                if v not in visitados:
                    explorar(v)                   # llamada recursiva

        explorar(inicio)
        return recorrido

    def componentes(self) -> list:
        """Lista de componentes conexas (cada una es una lista de vértices)."""
        if self.__dirigido:
            raise ValueError("Solo para grafos no dirigidos")
        pendientes = set(self.__ady)
        componentes = []
        for semilla in sorted(self.__ady):
            if semilla in pendientes:
                grupo = self.dfs(semilla)
                componentes.append(grupo)
                pendientes.difference_update(grupo)
        return componentes

    def camino_minimo(self, inicio: int, destinos: list) -> list | None:
        """Ruta con menos conexiones desde 'inicio' hasta el destino más cercano.

        Devuelve la lista de vértices (incluye inicio y destino) o None si no hay ruta.
        El diccionario 'anterior' guarda de dónde se descubrió cada vértice;
        sus claves también sirven como 'descubiertos'.
        """
        self.__validar(inicio)
        cola = ColaIncidencias()
        cola.encolar(inicio)
        anterior = {inicio: None}
        while not cola.esta_vacia():
            actual = cola.desencolar()
            if actual in destinos:                # BFS: el primero que sale es el más cercano
                ruta = []
                v = actual
                while v is not None:              # volver hacia atrás hasta el inicio
                    ruta.append(v)
                    v = anterior[v]
                ruta.reverse()
                return ruta
            for vecino in self.vecinos(actual):
                if vecino not in anterior:
                    anterior[vecino] = actual
                    cola.encolar(vecino)
        return None
