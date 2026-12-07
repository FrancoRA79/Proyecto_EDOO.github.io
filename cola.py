"""TAD Cola (FIFO) con nodos enlazados: referencias frente y final (Sesión 04).

Contrato:
    encolar(x)   -> inserta por el final.            O(1)
    desencolar() -> retira y devuelve el frente.     O(1)  (error si está vacía)
    frente()     -> consulta el frente sin retirarlo. O(1)  (error si está vacía)
    esta_vacia(), tamano()                            O(1)

Invariantes:
    - frente es None si y solo si final es None.
    - tamano es igual a la cantidad de nodos enlazados desde frente.

Se usa en dos lugares: reportes de incidencias (orden de llegada)
y como frontera del recorrido BFS del grafo.
"""

from __future__ import annotations

from nodo import Nodo


class ColaIncidencias:
    def __init__(self) -> None:
        self.__frente = None
        self.__final = None
        self.__tamano = 0

    def esta_vacia(self) -> bool:
        return self.__frente is None

    def tamano(self) -> int:
        return self.__tamano

    def encolar(self, valor: object) -> None:
        nuevo = Nodo(valor)
        if self.esta_vacia():
            self.__frente = nuevo          # primer elemento: es frente y final
        else:
            self.__final.siguiente = nuevo  # el antiguo final apunta al nuevo
        self.__final = nuevo
        self.__tamano += 1

    def desencolar(self) -> object:
        if self.esta_vacia():
            raise IndexError("Cola vacía")
        valor = self.__frente.dato
        self.__frente = self.__frente.siguiente
        if self.__frente is None:          # la cola quedó vacía
            self.__final = None
        self.__tamano -= 1
        return valor

    def frente(self) -> object:
        if self.esta_vacia():
            raise IndexError("Cola vacía")
        return self.__frente.dato
