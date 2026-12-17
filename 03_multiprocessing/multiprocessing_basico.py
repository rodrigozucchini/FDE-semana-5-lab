"""
MULTIPROCESSING EN PYTHON - Guía simple
=======================================

¿Qué es un proceso?
-------------------
Un proceso es un PROGRAMA PYTHON COMPLETO e independiente.
Con multiprocessing, tu programa crea varias copias de Python
que trabajan a la vez, cada una en un núcleo distinto de la CPU.

¿Por qué existe si ya hay threading?
------------------------------------
Por el GIL: en threading solo 1 hilo ejecuta código Python a la vez.
Cada proceso tiene SU PROPIO GIL -> sí trabajan realmente en paralelo.

- asyncio / threading -> para ESPERAS (red, archivos).
- multiprocessing     -> para CÁLCULOS pesados (CPU).

Ejecutar:  python multiprocessing_basico.py
"""

import multiprocessing
import os
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor


# ---------------------------------------------------------------------------
# Una función que CALCULA mucho (usa CPU, no espera nada)
# ---------------------------------------------------------------------------
# OJO: las funciones que mandes a otro proceso deben estar definidas
# arriba del todo del archivo (no lambdas ni funciones dentro de otras).
def calcular(n: int) -> int:
    # os.getpid() -> número (ID) del proceso que ejecuta esto.
    # Así vemos que cada cálculo corre en un proceso distinto.
    print(f"  [proceso {os.getpid()}] calculando...")
    return sum(i * i for i in range(n))


N = 5_000_000      # tamaño del cálculo
TAREAS = 4         # cuántos cálculos hacemos


# ---------------------------------------------------------------------------
# 1) Secuencial: un cálculo detrás de otro
# ---------------------------------------------------------------------------
def ejemplo_secuencial():
    print("\n--- 1) SECUENCIAL ---")
    inicio = time.perf_counter()

    for _ in range(TAREAS):
        calcular(N)

    print(f"Tardó: {time.perf_counter() - inicio:.1f} s")


# ---------------------------------------------------------------------------
# 2) Con hilos: NO mejora (por el GIL)
# ---------------------------------------------------------------------------
def ejemplo_hilos():
    print("\n--- 2) Con HILOS (no mejora por el GIL) ---")
    inicio = time.perf_counter()

    with ThreadPoolExecutor(max_workers=TAREAS) as pool:
        list(pool.map(calcular, [N] * TAREAS))

    # Fíjate: todos tienen el MISMO número de proceso.
    print(f"Tardó: {time.perf_counter() - inicio:.1f} s  (≈ igual que secuencial)")


# ---------------------------------------------------------------------------
# 3) Con procesos: multiprocessing.Process
# ---------------------------------------------------------------------------
# Se usa igual que threading.Thread: target, args, start(), join().
def ejemplo_process():
    print("\n--- 3) Con Process ---")
    inicio = time.perf_counter()

    procesos = []
    for _ in range(TAREAS):
        p = multiprocessing.Process(target=calcular, args=(N,))
        p.start()          # arranca una copia nueva de Python
        procesos.append(p)

    for p in procesos:
        p.join()           # espera a que termine

    # Cada uno tiene un número de proceso DISTINTO.
    print(f"Tardó: {time.perf_counter() - inicio:.1f} s  (más rápido!)")
    # OJO: Process tampoco devuelve el resultado. Usa el pool (ejemplo 5).


# ---------------------------------------------------------------------------
# 4) Los procesos NO comparten variables
# ---------------------------------------------------------------------------
# Cada proceso tiene su PROPIA memoria (una copia).
# Si un proceso cambia una variable, el programa principal no se entera.
contador = 0


def sumar_uno():
    global contador
    contador += 1
    print(f"  [proceso hijo] contador = {contador}")


def ejemplo_memoria():
    print("\n--- 4) Los procesos NO comparten memoria ---")
    p = multiprocessing.Process(target=sumar_uno)
    p.start()
    p.join()
    print(f"  [proceso principal] contador = {contador}  (sigue en 0!)")
    # Por eso NO hace falta Lock como en threading... pero para pasar
    # datos hay que DEVOLVERLOS (con el pool) en vez de usar globales.


# ---------------------------------------------------------------------------
# 5) La forma fácil y recomendada: ProcessPoolExecutor
# ---------------------------------------------------------------------------
# Igual que ThreadPoolExecutor, pero con procesos.
# - max_workers -> cuántos procesos (por defecto: los núcleos de tu CPU).
# - map()       -> resultados EN ORDEN.
def ejemplo_pool():
    print("\n--- 5) Con ProcessPoolExecutor ---")
    inicio = time.perf_counter()

    with ProcessPoolExecutor() as pool:
        resultados = list(pool.map(calcular, [N] * TAREAS))

    print(f"  Primer resultado: {resultados[0]}")
    print(f"Tardó: {time.perf_counter() - inicio:.1f} s  (más rápido!)")


# ---------------------------------------------------------------------------
# PUNTO DE ENTRADA
# ---------------------------------------------------------------------------
# ¡OBLIGATORIO con multiprocessing!
# Cada proceso nuevo puede volver a leer este archivo. Sin este 'if',
# cada copia crearía más procesos sin fin (en Windows y macOS da error).
if __name__ == "__main__":
    # cpu_count() -> cuántos núcleos tiene tu CPU (máximo útil de procesos).
    print(f"Tu CPU tiene {multiprocessing.cpu_count()} núcleos")
    print(f"Proceso principal: {os.getpid()}")

    ejemplo_secuencial()
    ejemplo_hilos()
    ejemplo_process()
    ejemplo_memoria()
    ejemplo_pool()


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# multiprocessing.Process(target=f, args=(x,)) -> crea un proceso
# p.start() / p.join()                         -> arrancar / esperar
# ProcessPoolExecutor()                        -> grupo de procesos (recomendado)
# pool.map(f, lista)                           -> resultados en orden
# multiprocessing.cpu_count()                  -> núcleos de tu CPU
# if __name__ == "__main__":                   -> OBLIGATORIO
#
# ¿Cuándo usar?  -> Cálculos pesados (CPU): procesar imágenes, datos, mates.
# ¿Cuándo NO?    -> Esperas (red, archivos): crear procesos es caro,
#                   ahí asyncio o threading son mejores.
