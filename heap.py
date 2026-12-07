"""TAD Min-Heap (cola de prioridad) guardado en un arreglo (Semana 09).

Para el nodo en el índice i:  padre = (i - 1) // 2,  hijo izquierdo = 2i + 1,  hijo derecho = 2i + 2.

Aquí el heap guarda Incidencias y compara con incidencia.clave() = (prioridad, orden):
    - sale primero la prioridad más baja (1 = más crítica);
    - si hay empate, sale la que llegó antes (menor orden).

Contrato:
    insertar(x)  -> añade al final y sube (sift-up).               O(log n)
    extraer()    -> quita la raíz, el último pasa a la raíz y baja (sift-down). O(log n)
    ver_primero()-> consulta la raíz sin quitarla.                  O(1)
    esta_vacio(), tamano()                                          O(1)

Invariante: para todo i > 0, clave(padre de i) <= clave(i).
"""

from __future__ import annotations

from modelos import Incidencia


class HeapAsistencia:
    def __init__(self) -> None:
        self.__a = []

    def esta_vacio(self) -> bool:
        return len(self.__a) == 0

    def tamano(self) -> int:
        return len(self.__a)

    def ver_primero(self) -> Incidencia:
        if self.esta_vacio():
            raise IndexError("Heap vacío")
        return self.__a[0]

    def insertar(self, incidencia: Incidencia) -> None:
        a = self.__a
        a.append(incidencia)                      # entra al final
        i = len(a) - 1
        while i > 0 and a[i].clave() < a[(i - 1) // 2].clave():
            p = (i - 1) // 2                      # sift-up
            a[i], a[p] = a[p], a[i]
            i = p

    def extraer(self) -> Incidencia:
        if self.esta_vacio():
            raise IndexError("Heap vacío")
        a = self.__a
        a[0], a[-1] = a[-1], a[0]                 # el último pasa a la raíz
        minimo = a.pop()
        i = 0
        while True:                               # sift-down
            l, r, m = 2 * i + 1, 2 * i + 2, i
            if l < len(a) and a[l].clave() < a[m].clave():
                m = l
            if r < len(a) and a[r].clave() < a[m].clave():
                m = r
            if m == i:
                break
            a[i], a[m] = a[m], a[i]
            i = m
        return minimo
