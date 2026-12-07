"""TAD Lista simplemente enlazada con referencias primero y ultimo (Sesión 03).

Se usa como bitácora del simulacro: guarda los eventos en orden cronológico.

Contrato:
    agregar(evento) -> inserta al final.   O(1) porque se conoce 'ultimo'
    recorrer()      -> lista con los eventos en orden. O(n)
    tamano()        -> cantidad de eventos. O(1)

Invariantes:
    - primero es None si y solo si ultimo es None.
    - ultimo.siguiente es siempre None.
"""

from nodo import Nodo


class BitacoraSimulacro:
    def __init__(self) -> None:
        self.__primero = None
        self.__ultimo = None
        self.__tamano = 0

    def agregar(self, evento: str) -> None:
        nuevo = Nodo(evento)
        if self.__primero is None:         # lista vacía
            self.__primero = nuevo
        else:
            self.__ultimo.siguiente = nuevo
        self.__ultimo = nuevo
        self.__tamano += 1

    def tamano(self) -> int:
        return self.__tamano

    def recorrer(self) -> list:
        eventos = []
        actual = self.__primero
        while actual is not None:
            eventos.append(actual.dato)
            actual = actual.siguiente
        return eventos
