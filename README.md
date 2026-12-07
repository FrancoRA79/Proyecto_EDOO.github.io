# Simulador académico de evacuación de campus (Grupo 10 - EDOO)

Simulación con datos ficticios; no es un sistema certificado de emergencias.

Ejecutar el programa:   python main.py
Ejecutar las pruebas:   python -m unittest -v test_campus

| Archivo | Contenido |
|---|---|
| nodo.py | Nodo (dato + siguiente) |
| modelos.py | Ambiente, Conexion, Incidencia |
| cola.py | ColaIncidencias (lista enlazada con frente/final) - reportes FIFO y frontera del BFS |
| bitacora.py | BitacoraSimulacro (lista enlazada con primero/ultimo) |
| heap.py | HeapAsistencia (min-heap en arreglo) |
| indice_ambientes.py | IndiceAmbientes (tabla hash, encadenamiento, h(k)=k MOD m) |
| grafo.py | GrafoCampus (diccionario de vecinos; BFS, DFS recursivo, componentes) |
| simulador.py | SimuladorEvacuacion (reglas del negocio) |
| main.py | Menú de consola |
| test_campus.py | 12 casos CP-01..CP-12 + pruebas de los TAD |
| generador_datos.py | Genera CSV sintéticos con semilla: `python generador_datos.py 50 2026` |
| cargador_csv.py | Carga los CSV al simulador (menú, opción 19) |
| experimentos.py | EXP-01 a EXP-03: `python experimentos.py` (escribe la carpeta resultados) |
| requirements.txt | No hay dependencias externas |

Datos de 100, 1 000 y 10 000 ambientes (misma semilla = mismos CSV):
    python generador_datos.py 100 2026 datos_100
    python generador_datos.py 1000 2026 datos_1000
    python generador_datos.py 10000 2026 datos_10000
No requiere paquetes externos (solo biblioteca estándar de Python 3).
