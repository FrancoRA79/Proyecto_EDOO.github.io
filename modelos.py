"""Clases de datos del dominio: Ambiente, Conexion e Incidencia.

Solo guardan información y validan sus datos; no contienen estructuras.
Si un dato es inválido lanzan ValueError (excepción controlada).
"""


class Ambiente:
    """Un recinto del campus (aula, pasillo, escalera, salida...)."""

    def __init__(self, codigo: int, tipo: str, pabellon: str, es_salida: bool = False) -> None:
        if type(codigo) is not int or codigo <= 0:
            raise ValueError("El código del ambiente debe ser un entero positivo")
        if not isinstance(tipo, str) or tipo.strip() == "":
            raise ValueError("El tipo del ambiente no puede estar vacío")
        if not isinstance(pabellon, str) or pabellon.strip() == "":
            raise ValueError("El pabellón del ambiente no puede estar vacío")
        self.codigo = codigo
        self.tipo = tipo
        self.pabellon = pabellon
        self.es_salida = es_salida
        self.personas = 0  # personas simuladas (sin datos personales)

    def __str__(self) -> str:
        texto = f"Ambiente {self.codigo} ({self.tipo}, pabellón {self.pabellon})"
        if self.es_salida:
            texto += " [SALIDA]"
        return texto


class Conexion:
    """Un pasillo o una escalera entre dos ambientes.

    Bloquear una conexión NO borra ambientes: solo cambia habilitada a False.
    """

    TIPOS = ("pasillo", "escalera")

    def __init__(self, origen: int, destino: int, tipo: str) -> None:
        if tipo not in Conexion.TIPOS:
            raise ValueError("El tipo de conexión debe ser 'pasillo' o 'escalera'")
        self.origen = origen
        self.destino = destino
        self.tipo = tipo
        self.habilitada = True


class Incidencia:
    """Un reporte del simulacro.

    prioridad: 1 (más crítica) a 5 (menos crítica).
    orden: número de llegada (1, 2, 3...); sirve para desempatar.
    """

    def __init__(self, orden: int, ambiente: int, prioridad: int) -> None:
        if type(prioridad) is not int or prioridad < 1 or prioridad > 5:
            raise ValueError("La prioridad debe ser un entero entre 1 y 5")
        self.orden = orden
        self.ambiente = ambiente
        self.prioridad = prioridad

    def clave(self) -> tuple:
        """Clave de comparación del heap: primero prioridad, luego orden de llegada."""
        return (self.prioridad, self.orden)

    def __str__(self) -> str:
        return f"Incidencia #{self.orden} (ambiente {self.ambiente}, prioridad {self.prioridad})"
