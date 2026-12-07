"""Pruebas automatizadas (unittest) de los TAD y de los 12 casos mínimos CP-01 ... CP-12.

Ejecutar:  python -m unittest -v test_campus
"""

import os
import tempfile
import unittest

from modelos import Ambiente, Incidencia
from cola import ColaIncidencias
from bitacora import BitacoraSimulacro
from heap import HeapAsistencia
from indice_ambientes import IndiceAmbientes
from grafo import GrafoCampus
from simulador import SimuladorEvacuacion
from generador_datos import generar
from cargador_csv import cargar_desde_csv


def crear_simulador() -> SimuladorEvacuacion:
    """Campus de prueba.

        1(salida) - 10 - 101 - 11 - 12 - 1      (anillo de 5 ambientes)
        2(salida) sola
        300 - 301                               (zona aislada, sin salida)
    """
    sim = SimuladorEvacuacion()
    sim.registrar_ambiente(1, "salida", "A", True)
    sim.registrar_ambiente(2, "salida", "B", True)
    for codigo in (10, 11, 12, 101, 300, 301):
        sim.registrar_ambiente(codigo, "aula", "A")
    sim.registrar_conexion(1, 10, "pasillo")
    sim.registrar_conexion(10, 101, "pasillo")
    sim.registrar_conexion(101, 11, "escalera")
    sim.registrar_conexion(11, 12, "pasillo")
    sim.registrar_conexion(12, 1, "pasillo")
    sim.registrar_conexion(300, 301, "pasillo")
    return sim


class TestCasosMinimos(unittest.TestCase):
    def setUp(self):
        self.sim = crear_simulador()

    def test_cp01_rechazar_ambiente_duplicado(self):
        self.assertFalse(self.sim.registrar_ambiente(10, "aula", "A"))
        self.assertEqual(self.sim.contar_ambientes(), 8)
        self.assertTrue(self.sim.eventos()[-1].startswith("ERROR"))

    def test_cp02_rechazar_conexion_a_ambiente_inexistente(self):
        antes = self.sim.contar_conexiones()
        self.assertFalse(self.sim.registrar_conexion(1, 999, "pasillo"))
        self.assertEqual(self.sim.contar_conexiones(), antes)

    def test_cp03_ambiente_que_ya_es_salida(self):
        self.assertEqual(self.sim.ruta_a_salida(1), [1])

    def test_cp04_salida_alcanzable_en_red_simple(self):
        self.assertEqual(self.sim.ruta_a_salida(10), [10, 1])

    def test_cp05_ambiente_sin_salida_alcanzable(self):
        self.assertIsNone(self.sim.ruta_a_salida(300))

    def test_cp06_ruta_con_minimo_de_enlaces(self):
        # 101 -> 10 -> 1 (2 conexiones) gana a 101 -> 11 -> 12 -> 1 (3 conexiones)
        self.assertEqual(self.sim.ruta_a_salida(101), [101, 10, 1])

    def test_cp07_recalcular_despues_de_bloqueo(self):
        self.assertTrue(self.sim.bloquear_conexion(10, 101))
        self.assertEqual(self.sim.ruta_a_salida(101), [101, 11, 12, 1])

    def test_cp08_restaurar_enlace_y_recuperar_alcance(self):
        self.sim.bloquear_conexion(10, 101)
        self.sim.habilitar_conexion(10, 101)
        self.assertEqual(self.sim.ruta_a_salida(101), [101, 10, 1])

    def test_cp09_componente_aislada_por_dfs(self):
        self.assertEqual(self.sim.zonas_sin_salida(), [[300, 301]])

    def test_cp10_reportes_en_orden_fifo(self):
        self.sim.reportar_incidencia(101, 3)
        self.sim.reportar_incidencia(10, 1)
        self.sim.reportar_incidencia(11, 2)
        ordenes = []
        for _ in range(3):
            ordenes.append(self.sim.atender_siguiente_reporte().orden)
        self.assertEqual(ordenes, [1, 2, 3])
        self.assertIsNone(self.sim.atender_siguiente_reporte())

    def test_cp11_desempatar_incidentes_iguales(self):
        self.sim.reportar_incidencia(101, 2)   # orden 1
        self.sim.reportar_incidencia(10, 1)    # orden 2
        self.sim.reportar_incidencia(11, 1)    # orden 3 (misma prioridad que la 2)
        self.assertEqual(self.sim.priorizar_reportes(), 3)
        ordenes = []
        for _ in range(3):
            ordenes.append(self.sim.atender_mas_critica().orden)
        self.assertEqual(ordenes, [2, 3, 1])

    def test_cp12_conteos_coherentes_tras_bloqueos_multiples(self):
        self.assertEqual(self.sim.contar_conexiones(), (6, 6, 0))
        self.sim.bloquear_conexion(10, 101)
        self.sim.bloquear_conexion(11, 12)
        self.sim.bloquear_conexion(1, 12)
        self.assertEqual(self.sim.contar_conexiones(), (6, 3, 3))
        self.assertFalse(self.sim.bloquear_conexion(1, 12))      # operación repetida
        self.assertEqual(self.sim.contar_conexiones(), (6, 3, 3))
        self.sim.habilitar_conexion(11, 12)
        self.assertEqual(self.sim.contar_conexiones(), (6, 4, 2))
        self.assertEqual(self.sim.contar_ambientes(), 8)         # bloquear no borra ambientes


class TestSimuladorExtra(unittest.TestCase):
    def test_comparar_accesibilidad_antes_y_despues(self):
        sim = crear_simulador()
        antes = sim.reporte_accesibilidad()
        sim.bloquear_conexion(10, 101)
        despues = sim.reporte_accesibilidad()
        cambios = sim.comparar_accesibilidad(antes, despues)
        self.assertEqual(cambios, ["Ambiente 101: 2 conexiones -> 3 conexiones"])

    def test_personas_sin_salida(self):
        sim = crear_simulador()
        sim.registrar_personas(300, 7)
        sim.registrar_personas(301, 3)
        sim.registrar_personas(10, 50)
        self.assertEqual(sim.personas_sin_salida(), 10)
        self.assertFalse(sim.registrar_personas(10, -1))

    def test_personas_por_pabellon(self):
        sim = crear_simulador()
        sim.registrar_personas(10, 5)     # pabellón A
        sim.registrar_personas(101, 7)    # pabellón A
        sim.registrar_personas(2, 3)      # pabellón B
        self.assertEqual(sim.personas_por_pabellon(), {"A": 12, "B": 3})

    def test_generador_es_determinista_y_el_cargador_lo_lee(self):
        with tempfile.TemporaryDirectory() as base:
            carpeta1 = os.path.join(base, "uno")
            carpeta2 = os.path.join(base, "dos")
            conexiones = generar(20, 7, carpeta1)
            generar(20, 7, carpeta2)
            for nombre in ("ambientes.csv", "conexiones.csv", "incidencias.csv", "ocupacion_simulada.csv"):
                with open(os.path.join(carpeta1, nombre), encoding="utf-8") as a:
                    with open(os.path.join(carpeta2, nombre), encoding="utf-8") as b:
                        self.assertEqual(a.read(), b.read())
            sim = SimuladorEvacuacion()
            cargar_desde_csv(sim, carpeta1)
            self.assertEqual(sim.contar_ambientes(), 20)
            total, habilitadas, bloqueadas = sim.contar_conexiones()
            self.assertEqual(total, conexiones)
            self.assertEqual(habilitadas + bloqueadas, total)
            self.assertEqual(sim.reportes_pendientes(), 4)   # 20 // 5 incidencias
            self.assertEqual(len(sim.eventos()) > 0, True)


    def test_entradas_invalidas_se_registran(self):
        sim = SimuladorEvacuacion()
        self.assertFalse(sim.registrar_ambiente(-5, "aula", "A"))
        self.assertFalse(sim.registrar_ambiente("x", "aula", "A"))
        self.assertIsNone(sim.reportar_incidencia(1, 1))
        sim.registrar_entrada_invalida("abc")
        for evento in sim.eventos():
            self.assertTrue(evento.startswith("ERROR"))
        self.assertEqual(len(sim.eventos()), 4)


class TestTAD(unittest.TestCase):
    def test_cola_fifo_y_vacia(self):
        cola = ColaIncidencias()
        self.assertTrue(cola.esta_vacia())
        for x in (1, 2, 3):
            cola.encolar(x)
        self.assertEqual(cola.frente(), 1)
        self.assertEqual(cola.tamano(), 3)
        self.assertEqual([cola.desencolar(), cola.desencolar(), cola.desencolar()], [1, 2, 3])
        self.assertTrue(cola.esta_vacia())
        with self.assertRaises(IndexError):
            cola.desencolar()
        cola.encolar(9)                      # la cola sigue funcionando tras vaciarse
        self.assertEqual(cola.desencolar(), 9)

    def test_bitacora_conserva_el_orden(self):
        bitacora = BitacoraSimulacro()
        for texto in ("a", "b", "c"):
            bitacora.agregar(texto)
        self.assertEqual(bitacora.recorrer(), ["a", "b", "c"])
        self.assertEqual(bitacora.tamano(), 3)

    def test_heap_extrae_en_orden_y_cumple_invariante(self):
        heap = HeapAsistencia()
        datos = [(3, 1), (1, 2), (2, 3), (1, 4), (5, 5), (2, 6), (3, 7), (4, 8)]
        for prioridad, orden in datos:
            heap.insertar(Incidencia(orden, 1, prioridad))
        claves = []
        while not heap.esta_vacio():
            claves.append(heap.extraer().clave())
        self.assertEqual(claves, sorted(claves))
        self.assertEqual(len(claves), 8)
        with self.assertRaises(IndexError):
            heap.extraer()

    def test_hash_maneja_colisiones(self):
        indice = IndiceAmbientes(11)           # 1, 12 y 23 caen en la casilla 1
        for codigo in (1, 12, 23):
            indice.insertar(Ambiente(codigo, "aula", "A"))
        self.assertEqual(indice.tamano(), 3)
        for codigo in (1, 12, 23):
            self.assertEqual(indice.buscar(codigo).codigo, codigo)
        self.assertIsNone(indice.buscar(34))   # también cae en la casilla 1, pero no existe
        with self.assertRaises(ValueError):
            indice.insertar(Ambiente(12, "aula", "A"))

    def test_hash_rehash_conserva_todos_los_ambientes(self):
        indice = IndiceAmbientes(11)
        for codigo in range(1, 41):
            indice.insertar(Ambiente(codigo, "aula", "A"))
        self.assertGreater(indice.capacidad(), 11)          # hubo rehashing
        self.assertLessEqual(indice.factor_de_carga(), 0.75)
        self.assertEqual(indice.tamano(), 40)
        for codigo in range(1, 41):
            self.assertEqual(indice.buscar(codigo).codigo, codigo)
        self.assertIsNone(indice.buscar(41))

    def test_grafo_bfs_dfs_componentes(self):
        g = GrafoCampus()
        for v in (1, 2, 3, 4, 5, 6):
            g.agregar_vertice(v)
        g.agregar_arista(1, 2, "pasillo")
        g.agregar_arista(1, 3, "pasillo")
        g.agregar_arista(2, 4, "pasillo")
        g.agregar_arista(3, 4, "escalera")
        g.agregar_arista(5, 6, "pasillo")
        self.assertEqual(g.bfs(1), [1, 2, 3, 4])
        self.assertEqual(g.dfs(1), [1, 2, 4, 3])
        self.assertEqual(g.componentes(), [[1, 2, 4, 3], [5, 6]])
        with self.assertRaises(KeyError):
            g.agregar_arista(1, 99, "pasillo")
        with self.assertRaises(ValueError):
            g.agregar_arista(1, 2, "pasillo")
        with self.assertRaises(ValueError):
            g.agregar_vertice(1)
        with self.assertRaises(ValueError):
            g.agregar_arista(3, 5, "tunel")

    def test_grafo_bloqueo_es_simetrico_y_no_borra_vertices(self):
        g = GrafoCampus()
        for v in (1, 2):
            g.agregar_vertice(v)
        g.agregar_arista(1, 2, "pasillo")
        g.bloquear(2, 1)                       # se bloquea desde el otro extremo
        self.assertEqual(g.vecinos(1), [])
        self.assertEqual(g.vecinos(2), [])
        self.assertEqual(g.vertices(), [1, 2])

    def test_grafo_dirigido_respeta_el_sentido(self):
        g = GrafoCampus(dirigido=True)
        for v in (1, 2):
            g.agregar_vertice(v)
        g.agregar_arista(1, 2, "pasillo")
        self.assertEqual(g.vecinos(1), [2])
        self.assertEqual(g.vecinos(2), [])
        with self.assertRaises(ValueError):
            g.componentes()


if __name__ == "__main__":
    unittest.main()
