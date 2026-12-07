"""Interfaz de consola del simulador de evacuación (solo muestra y pide datos).

Ejecutar:  python main.py
Todo es un simulacro académico con datos ficticios; no es un sistema de emergencias real.
"""

from __future__ import annotations

from simulador import SimuladorEvacuacion
from cargador_csv import cargar_desde_csv


def cargar_campus_ejemplo(sim: SimuladorEvacuacion) -> None:
    """Campus ficticio: 2 salidas, 2 pabellones y una zona aislada (300-301)."""
    # (código, tipo, pabellón, es_salida)
    ambientes = [
        (1, "salida", "A", True), (2, "salida", "B", True),
        (10, "pasillo", "A", False), (11, "escalera", "A", False),
        (101, "aula", "A", False), (102, "aula", "A", False), (111, "aula", "A", False),
        (20, "pasillo", "B", False), (201, "aula", "B", False), (202, "aula", "B", False),
        (300, "laboratorio", "C", False), (301, "aula", "C", False),
    ]
    for codigo, tipo, pabellon, es_salida in ambientes:
        sim.registrar_ambiente(codigo, tipo, pabellon, es_salida)

    # (origen, destino, tipo)
    conexiones = [
        (1, 10, "pasillo"), (10, 101, "pasillo"), (10, 102, "pasillo"),
        (10, 11, "escalera"), (11, 111, "escalera"), (10, 20, "pasillo"),
        (20, 2, "pasillo"), (20, 201, "pasillo"), (20, 202, "pasillo"),
        (300, 301, "pasillo"),
    ]
    for origen, destino, tipo in conexiones:
        sim.registrar_conexion(origen, destino, tipo)

    # personas simuladas (sin datos personales)
    personas = [(101, 30), (102, 25), (111, 20), (201, 40), (202, 35), (301, 10)]
    for codigo, cantidad in personas:
        sim.registrar_personas(codigo, cantidad)


def leer_entero(sim: SimuladorEvacuacion, mensaje: str) -> int | None:
    """Lee un entero. Si el texto no es válido, lo registra como entrada inválida y devuelve None."""
    texto = input(mensaje)
    try:
        return int(texto)
    except ValueError:
        sim.registrar_entrada_invalida(texto)
        print("Entrada inválida: se esperaba un número entero.")
        return None


def texto_ruta(ruta: list) -> str:
    texto = ""
    for i in range(len(ruta)):
        if i > 0:
            texto += " -> "
        texto += str(ruta[i])
    return texto


def mostrar_ruta(sim: SimuladorEvacuacion) -> None:
    codigo = leer_entero(sim, "Ambiente de origen: ")
    if codigo is None:
        return
    ruta = sim.ruta_a_salida(codigo)
    if ruta is None:
        print("No hay salida alcanzable (o el ambiente no existe). Revise la bitácora.")
    elif len(ruta) == 1:
        print("Ese ambiente ya es una salida (0 conexiones).")
    else:
        print("Ruta:", texto_ruta(ruta), f"({len(ruta) - 1} conexiones)")


def mostrar_zonas(sim: SimuladorEvacuacion) -> None:
    zonas = sim.zonas_sin_salida()
    if len(zonas) == 0:
        print("Todas las zonas tienen al menos una salida.")
    for zona in zonas:
        print("Zona sin salida:", zona)
    print("Personas simuladas sin salida alcanzable:", sim.personas_sin_salida())


def mostrar_accesibilidad(reporte: dict) -> None:
    for codigo, distancia in reporte.items():
        if distancia is None:
            print(f"  Ambiente {codigo}: SIN salida")
        else:
            print(f"  Ambiente {codigo}: salida a {distancia} conexiones")


def registrar_ambiente_menu(sim: SimuladorEvacuacion) -> None:
    codigo = leer_entero(sim, "Código (entero positivo): ")
    if codigo is None:
        return
    tipo = input("Tipo (aula, pasillo, escalera, salida...): ")
    pabellon = input("Pabellón: ")
    es_salida = input("¿Es salida? (s/n): ").lower() == "s"
    if sim.registrar_ambiente(codigo, tipo, pabellon, es_salida):
        print("Ambiente registrado.")
    else:
        print("No se pudo registrar (ver bitácora).")


def registrar_conexion_menu(sim: SimuladorEvacuacion) -> None:
    origen = leer_entero(sim, "Ambiente origen: ")
    destino = leer_entero(sim, "Ambiente destino: ")
    if origen is None or destino is None:
        return
    tipo = input("Tipo (pasillo/escalera): ")
    if sim.registrar_conexion(origen, destino, tipo):
        print("Conexión registrada.")
    else:
        print("No se pudo registrar (ver bitácora).")


def cambiar_bloqueo(sim: SimuladorEvacuacion, bloquear: bool) -> None:
    origen = leer_entero(sim, "Ambiente origen: ")
    destino = leer_entero(sim, "Ambiente destino: ")
    if origen is None or destino is None:
        return
    if bloquear:
        correcto = sim.bloquear_conexion(origen, destino)
    else:
        correcto = sim.habilitar_conexion(origen, destino)
    if correcto:
        print("Hecho.")
    else:
        print("No se pudo (ver bitácora).")


def reportar_menu(sim: SimuladorEvacuacion) -> None:
    codigo = leer_entero(sim, "Ambiente del incidente: ")
    prioridad = leer_entero(sim, "Prioridad (1 = más crítica ... 5): ")
    if codigo is None or prioridad is None:
        return
    incidencia = sim.reportar_incidencia(codigo, prioridad)
    if incidencia is None:
        print("No se pudo reportar (ver bitácora).")
    else:
        print("Reporte recibido:", incidencia)


def mostrar_menu() -> None:
    print("\n===== SIMULADOR ACADÉMICO DE EVACUACIÓN =====")
    print(" 1. Cargar campus de ejemplo")
    print(" 2. Registrar ambiente")
    print(" 3. Registrar conexión (pasillo/escalera)")
    print(" 4. Buscar ambiente por código (hash)")
    print(" 5. Bloquear conexión")
    print(" 6. Habilitar conexión")
    print(" 7. Buscar salida más cercana (BFS)")
    print(" 8. Zonas sin salida (DFS)")
    print(" 9. Registrar personas simuladas")
    print("10. Reportar incidencia (cola)")
    print("11. Atender reporte por orden de llegada (FIFO)")
    print("12. Pasar reportes al heap")
    print("13. Atender incidencia más crítica (heap)")
    print("14. Reporte de accesibilidad")
    print("15. Guardar estado 'antes' del bloqueo")
    print("16. Comparar 'antes' con el estado actual")
    print("17. Ver bitácora")
    print("18. Personas simuladas por pabellón")
    print("19. Cargar campus desde CSV (carpeta datos)")
    print(" 0. Salir")


def main() -> None:
    sim = SimuladorEvacuacion()
    antes = None
    while True:
        mostrar_menu()
        opcion = leer_entero(sim, "Opción: ")
        if opcion is None:
            continue
        if opcion == 0:
            print("Fin del simulacro.")
            break
        elif opcion == 1:
            cargar_campus_ejemplo(sim)
            print("Campus de ejemplo cargado:", sim.contar_ambientes(), "ambientes.")
        elif opcion == 2:
            registrar_ambiente_menu(sim)
        elif opcion == 3:
            registrar_conexion_menu(sim)
        elif opcion == 4:
            codigo = leer_entero(sim, "Código a buscar: ")
            if codigo is not None:
                ambiente = sim.buscar_ambiente(codigo)
                if ambiente is None:
                    print("No existe ese ambiente.")
                else:
                    print(ambiente, "| personas:", ambiente.personas)
        elif opcion == 5:
            cambiar_bloqueo(sim, True)
        elif opcion == 6:
            cambiar_bloqueo(sim, False)
        elif opcion == 7:
            mostrar_ruta(sim)
        elif opcion == 8:
            mostrar_zonas(sim)
        elif opcion == 9:
            codigo = leer_entero(sim, "Ambiente: ")
            cantidad = leer_entero(sim, "Cantidad de personas: ")
            if codigo is not None and cantidad is not None:
                if sim.registrar_personas(codigo, cantidad):
                    print("Personas registradas.")
                else:
                    print("No se pudo registrar (ver bitácora).")
        elif opcion == 10:
            reportar_menu(sim)
        elif opcion == 11:
            incidencia = sim.atender_siguiente_reporte()
            if incidencia is None:
                print("No hay reportes pendientes.")
            else:
                print("Atendida:", incidencia)
        elif opcion == 12:
            print("Reportes pasados al heap:", sim.priorizar_reportes())
        elif opcion == 13:
            incidencia = sim.atender_mas_critica()
            if incidencia is None:
                print("No hay incidencias en el heap.")
            else:
                print("Atendida:", incidencia)
        elif opcion == 14:
            mostrar_accesibilidad(sim.reporte_accesibilidad())
            total, habilitadas, bloqueadas = sim.contar_conexiones()
            print(f"Conexiones: {total} (habilitadas {habilitadas}, bloqueadas {bloqueadas})")
        elif opcion == 15:
            antes = sim.reporte_accesibilidad()
            print("Estado 'antes' guardado.")
        elif opcion == 16:
            if antes is None:
                print("Primero guarde el estado 'antes' (opción 15).")
            else:
                cambios = sim.comparar_accesibilidad(antes, sim.reporte_accesibilidad())
                if len(cambios) == 0:
                    print("Sin cambios de accesibilidad.")
                for linea in cambios:
                    print(linea)
        elif opcion == 17:
            for evento in sim.eventos():
                print("-", evento)
        elif opcion == 18:
            for pabellon, total in sim.personas_por_pabellon().items():
                print(f"  Pabellón {pabellon}: {total} personas")
        elif opcion == 19:
            carpeta = input("Carpeta con los CSV (Enter = datos): ") or "datos"
            try:
                cargar_desde_csv(sim, carpeta)
                print("Cargados:", sim.contar_ambientes(), "ambientes.")
            except OSError:
                print("No se encontró la carpeta o algún CSV (genere los datos con generador_datos.py).")
        else:
            print("Opción no válida.")


if __name__ == "__main__":
    main()
