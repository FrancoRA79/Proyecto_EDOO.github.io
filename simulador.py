"""Capa de dominio: SimuladorEvacuacion.

Integra los TAD (hash, grafo, cola, heap, lista enlazada) y aplica las reglas del negocio.
No imprime ni pide datos: eso lo hace main.py (separación interfaz / dominio / TAD).

Manejo de errores: los TAD y los modelos lanzan excepciones; aquí se capturan,
se registran en la bitácora como "ERROR: ..." y la operación devuelve False o None.
"""

from __future__ import annotations

from modelos import Ambiente, Incidencia
from indice_ambientes import IndiceAmbientes
from grafo import GrafoCampus
from cola import ColaIncidencias
from heap import HeapAsistencia
from bitacora import BitacoraSimulacro


class SimuladorEvacuacion:
    def __init__(self, capacidad_hash: int = 11) -> None:
        self.__indice = IndiceAmbientes(capacidad_hash)  # hash: código -> Ambiente
        self.__grafo = GrafoCampus()             # conexiones entre ambientes
        self.__reportes = ColaIncidencias()      # reportes en orden de llegada (FIFO)
        self.__heap = HeapAsistencia()           # reportes por criticidad
        self.__bitacora = BitacoraSimulacro()    # eventos del simulacro
        self.__salidas = []                      # códigos de los ambientes que son salida
        self.__siguiente_orden = 1               # número de llegada de la próxima incidencia

    # ---------- auxiliares privados ----------
    def __error(self, e) -> bool:
        self.__bitacora.agregar("ERROR: " + str(e.args[0]))
        return False

    def __exigir_ambiente(self, codigo: int) -> Ambiente:
        ambiente = self.__indice.buscar(codigo)
        if ambiente is None:
            raise ValueError(f"No existe el ambiente {codigo}")
        return ambiente

    def __texto_distancia(self, distancia) -> str:
        if distancia is None:
            return "sin salida"
        return f"{distancia} conexiones"

    # ---------- RF-01, RF-02, RF-03: ambientes y conexiones ----------
    def registrar_ambiente(self, codigo: int, tipo: str, pabellon: str, es_salida: bool = False) -> bool:
        try:
            ambiente = Ambiente(codigo, tipo, pabellon, es_salida)
            self.__indice.insertar(ambiente)         # rechaza duplicados
            self.__grafo.agregar_vertice(codigo)
        except (ValueError, KeyError) as e:
            return self.__error(e)
        if es_salida:
            self.__salidas.append(codigo)
        self.__bitacora.agregar(f"Registrado: {ambiente}")
        return True

    def registrar_conexion(self, origen: int, destino: int, tipo: str = "pasillo") -> bool:
        try:
            self.__exigir_ambiente(origen)
            self.__exigir_ambiente(destino)
            self.__grafo.agregar_arista(origen, destino, tipo)
        except (ValueError, KeyError) as e:
            return self.__error(e)
        self.__bitacora.agregar(f"Conexión registrada ({tipo}): {origen} - {destino}")
        return True

    def buscar_ambiente(self, codigo: int) -> Ambiente | None:
        try:
            return self.__indice.buscar(codigo)
        except ValueError as e:
            self.__error(e)
            return None

    # ---------- RF-04: bloqueos ----------
    def bloquear_conexion(self, origen: int, destino: int) -> bool:
        try:
            self.__grafo.bloquear(origen, destino)
        except (ValueError, KeyError) as e:
            return self.__error(e)
        self.__bitacora.agregar(f"Conexión BLOQUEADA: {origen} - {destino}")
        return True

    def habilitar_conexion(self, origen: int, destino: int) -> bool:
        try:
            self.__grafo.habilitar(origen, destino)
        except (ValueError, KeyError) as e:
            return self.__error(e)
        self.__bitacora.agregar(f"Conexión HABILITADA: {origen} - {destino}")
        return True

    # ---------- RF-05: BFS hasta la salida más cercana ----------
    def ruta_a_salida(self, codigo: int) -> list | None:
        """Devuelve la ruta (lista de códigos) o None si no hay salida alcanzable."""
        try:
            self.__exigir_ambiente(codigo)
            ruta = self.__grafo.camino_minimo(codigo, self.__salidas)
        except (ValueError, KeyError) as e:
            self.__error(e)
            return None
        if ruta is None:
            self.__bitacora.agregar(f"Ambiente {codigo}: SIN salida alcanzable")
        elif len(ruta) == 1:
            self.__bitacora.agregar(f"Ambiente {codigo}: ya es una salida")
        else:
            self.__bitacora.agregar(f"Ambiente {codigo}: salida {ruta[-1]} a {len(ruta) - 1} conexiones")
        return ruta

    # ---------- RF-06: DFS y zonas sin salida ----------
    def zonas_sin_salida(self) -> list:
        """Componentes (por DFS) que no contienen ninguna salida."""
        zonas = []
        for componente in self.__grafo.componentes():
            tiene_salida = False
            for codigo in componente:
                if codigo in self.__salidas:
                    tiene_salida = True
            if not tiene_salida:
                zonas.append(componente)
        self.__bitacora.agregar(f"Zonas sin salida: {len(zonas)}")
        return zonas

    # ---------- RF-07: personas simuladas ----------
    def registrar_personas(self, codigo: int, cantidad: int) -> bool:
        try:
            ambiente = self.__exigir_ambiente(codigo)
            if type(cantidad) is not int or cantidad < 0:
                raise ValueError("La cantidad de personas debe ser un entero no negativo")
        except ValueError as e:
            return self.__error(e)
        ambiente.personas = cantidad
        self.__bitacora.agregar(f"Personas simuladas en {codigo}: {cantidad}")
        return True

    def personas_por_pabellon(self) -> dict:
        """RF-07: total de personas simuladas por sector (pabellón)."""
        totales = {}
        for codigo in self.__grafo.vertices():
            ambiente = self.__indice.buscar(codigo)
            if ambiente.pabellon not in totales:
                totales[ambiente.pabellon] = 0
            totales[ambiente.pabellon] += ambiente.personas
        return totales

    # ---------- RF-08, RF-09: reportes (cola) e incidencias prioritarias (heap) ----------
    def reportar_incidencia(self, codigo: int, prioridad: int) -> Incidencia | None:
        """Encola el reporte (orden de llegada). Devuelve la Incidencia o None si hubo error."""
        try:
            self.__exigir_ambiente(codigo)
            incidencia = Incidencia(self.__siguiente_orden, codigo, prioridad)
        except ValueError as e:
            self.__error(e)
            return None
        self.__siguiente_orden += 1
        self.__reportes.encolar(incidencia)
        self.__bitacora.agregar(f"Reporte recibido: {incidencia}")
        return incidencia

    def atender_siguiente_reporte(self) -> Incidencia | None:
        """Atiende por orden de llegada (FIFO). Devuelve la Incidencia o None si no hay."""
        if self.__reportes.esta_vacia():
            self.__error(ValueError("No hay reportes pendientes en la cola"))
            return None
        incidencia = self.__reportes.desencolar()
        self.__bitacora.agregar(f"Reporte atendido (llegada): {incidencia}")
        return incidencia

    def priorizar_reportes(self) -> int:
        """Pasa todos los reportes de la cola al heap. Devuelve cuántos pasó."""
        pasados = 0
        while not self.__reportes.esta_vacia():
            self.__heap.insertar(self.__reportes.desencolar())
            pasados += 1
        self.__bitacora.agregar(f"Reportes pasados al heap: {pasados}")
        return pasados

    def atender_mas_critica(self) -> Incidencia | None:
        """Atiende la incidencia de mayor criticidad (empate: la que llegó antes)."""
        if self.__heap.esta_vacio():
            self.__error(ValueError("No hay incidencias en el heap"))
            return None
        incidencia = self.__heap.extraer()
        self.__bitacora.agregar(f"Incidencia atendida (criticidad): {incidencia}")
        return incidencia

    def reportes_pendientes(self) -> int:
        return self.__reportes.tamano()

    def incidencias_en_heap(self) -> int:
        return self.__heap.tamano()

    # ---------- RF-10: accesibilidad antes / después ----------
    def reporte_accesibilidad(self) -> dict:
        """{codigo: conexiones hasta la salida más cercana, o None si no hay salida alcanzable}."""
        reporte = {}
        for codigo in self.__grafo.vertices():
            ruta = self.__grafo.camino_minimo(codigo, self.__salidas)
            if ruta is None:
                reporte[codigo] = None
            else:
                reporte[codigo] = len(ruta) - 1
        return reporte

    def comparar_accesibilidad(self, antes: dict, despues: dict) -> list:
        """Líneas de texto con los ambientes cuya accesibilidad cambió."""
        cambios = []
        for codigo in despues:
            if codigo in antes and antes[codigo] != despues[codigo]:
                cambios.append(
                    f"Ambiente {codigo}: {self.__texto_distancia(antes[codigo])}"
                    f" -> {self.__texto_distancia(despues[codigo])}"
                )
        return cambios

    def personas_sin_salida(self) -> int:
        total = 0
        for codigo, distancia in self.reporte_accesibilidad().items():
            if distancia is None:
                total += self.__indice.buscar(codigo).personas
        return total

    # ---------- consultas generales ----------
    def contar_ambientes(self) -> int:
        return self.__indice.tamano()

    def contar_conexiones(self) -> tuple:
        """(total, habilitadas, bloqueadas)"""
        return self.__grafo.contar_conexiones()

    def registrar_entrada_invalida(self, texto: str) -> None:
        self.__bitacora.agregar(f"ERROR: entrada inválida '{texto}'")

    def eventos(self) -> list:
        return self.__bitacora.recorrer()
