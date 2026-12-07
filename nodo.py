"""Nodo: unidad básica de las estructuras enlazadas (Sesión 03).

Un nodo combina un DATO con una REFERENCIA al nodo siguiente.
siguiente = None significa "no hay nodo posterior" (el NULO de la teoría).
"""


class Nodo:
    def __init__(self, dato: object) -> None:
        self.dato = dato
        self.siguiente = None
