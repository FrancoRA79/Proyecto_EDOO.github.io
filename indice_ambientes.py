"""TAD Tabla hash con encadenamiento separado (Semana 07).

Clave: código entero del ambiente.   Función hash didáctica: h(k) = k MOD m.
Cada casilla de la tabla guarda una cadena de nodos (lista enlazada) con los
ambientes que cayeron en esa casilla (colisiones).

Contrato:
    insertar(ambiente) -> añade al inicio de su cadena. Error si el código ya existe.
    buscar(codigo)     -> devuelve el Ambiente o None si no existe.
    tamano()           -> cantidad de ambientes.
    Rehashing: si n/m supera 0.75, m pasa a 2m + 1 y se reinsertan todos los nodos (O(n) ocasional).
    Costo esperado O(1); si todo cae en una sola cadena, O(n).

Invariantes:
    - Un ambiente con código k solo puede estar en la cadena tabla[k MOD m].
    - No hay dos ambientes con el mismo código.
    - tamano es igual al total de nodos de todas las cadenas.
    - Después de insertar, n/m <= 0.75.
"""

from __future__ import annotations

from nodo import Nodo
from modelos import Ambiente


FACTOR_MAXIMO = 0.75      # si alfa = n/m supera este valor se hace rehashing


class IndiceAmbientes:
    def __init__(self, capacidad: int = 11) -> None:
        if type(capacidad) is not int or capacidad <= 0:
            raise ValueError("La capacidad debe ser un entero positivo")
        self.__m = capacidad
        self.__tabla = [None] * capacidad   # cada casilla: primer nodo de su cadena (o None)
        self.__tamano = 0

    def __indice(self, codigo: int) -> int:
        if type(codigo) is not int:
            raise ValueError("El código del ambiente debe ser un número entero")
        return codigo % self.__m            # h(k) = k MOD m

    def tamano(self) -> int:
        return self.__tamano

    def capacidad(self) -> int:
        return self.__m

    def factor_de_carga(self) -> float:
        return self.__tamano / self.__m          # alfa = n / m

    def buscar(self, codigo: int) -> Ambiente | None:
        i = self.__indice(codigo)
        actual = self.__tabla[i]
        while actual is not None:           # recorrer la cadena
            if actual.dato.codigo == codigo:
                return actual.dato
            actual = actual.siguiente
        return None

    def insertar(self, ambiente: Ambiente) -> None:
        if self.buscar(ambiente.codigo) is not None:
            raise ValueError(f"Ambiente duplicado: {ambiente.codigo}")
        i = self.__indice(ambiente.codigo)
        nuevo = Nodo(ambiente)
        nuevo.siguiente = self.__tabla[i]   # igual que insertar al inicio en una lista
        self.__tabla[i] = nuevo
        self.__tamano += 1
        if self.factor_de_carga() > FACTOR_MAXIMO:
            self.__rehash()

    def __rehash(self) -> None:
        """Crea una tabla mayor y REINSERTA cada nodo recalculando su índice (no copia posiciones)."""
        antigua = self.__tabla
        self.__m = 2 * self.__m + 1
        self.__tabla = [None] * self.__m
        for cabeza in antigua:
            actual = cabeza
            while actual is not None:
                siguiente = actual.siguiente     # guardar antes de mover el nodo
                i = self.__indice(actual.dato.codigo)
                actual.siguiente = self.__tabla[i]
                self.__tabla[i] = actual
                actual = siguiente
