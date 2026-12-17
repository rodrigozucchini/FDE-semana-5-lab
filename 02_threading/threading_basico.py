"""
THREADING EN PYTHON - Guía simple
=================================

¿Qué es un hilo (thread)?
-------------------------
Un hilo es un "trabajador" dentro de tu programa. Con varios hilos,
tu programa puede hacer varias cosas a la vez.

Mientras un hilo ESPERA (internet, archivos...), otro puede trabajar.

Diferencia con asyncio:
- asyncio   -> 1 solo hilo que alterna entre tareas (cuando haces await).
- threading -> varios hilos; el sistema operativo decide cuándo cambia.

Ventaja de threading: funciona con código NORMAL (sin async/await),
por ejemplo librerías como 'requests' que no son async.

Ejecutar:  python threading_basico.py
"""

import threading
import time
from concurrent.futures import ThreadPoolExecutor


# ---------------------------------------------------------------------------
# Una función normal (NO async) que simula una espera
# ---------------------------------------------------------------------------
def descargar(archivo: str, segundos: float) -> str:
    # threading.current_thread().name -> nombre del hilo que ejecuta esto
    print(f"  [{threading.current_thread().name}] descargando {archivo}...")
    time.sleep(segundos)  # aquí SÍ se usa time.sleep (no es async)
    print(f"  [{threading.current_thread().name}] {archivo} listo")
    return archivo


# ---------------------------------------------------------------------------
# 1) Sin hilos: una cosa detrás de otra
# ---------------------------------------------------------------------------
def ejemplo_secuencial():
    print("\n--- Ejemplo SECUENCIAL ---")
    inicio = time.perf_counter()  # arranco el cronómetro

    descargar("foto.jpg", 1)
    descargar("video.mp4", 1)
    descargar("musica.mp3", 1)

    print(f"Tardó: {time.perf_counter() - inicio:.1f} s  (≈3 s)")


# ---------------------------------------------------------------------------
# 2) Con hilos: threading.Thread
# ---------------------------------------------------------------------------
def ejemplo_threads():
    print("\n--- Ejemplo con Thread ---")
    inicio = time.perf_counter()

    archivos = ["foto.jpg", "video.mp4", "musica.mp3"]
    hilos = []

    for archivo in archivos:
        # Thread(target=función, args=(argumentos,)) crea el hilo.
        # Todavía NO arranca.
        hilo = threading.Thread(target=descargar, args=(archivo, 1))
        hilo.start()      # start() -> el hilo empieza a trabajar YA
        hilos.append(hilo)

    # join() -> "espera a que este hilo termine".
    # Sin join, el programa seguiría sin esperar a los hilos.
    for hilo in hilos:
        hilo.join()

    print(f"Tardó: {time.perf_counter() - inicio:.1f} s  (≈1 s, no 3!)")
    # OJO: Thread no te devuelve el resultado de la función.
    # Para eso usa ThreadPoolExecutor (ejemplo 4).


# ---------------------------------------------------------------------------
# 3) El peligro: varios hilos tocando la MISMA variable -> Lock
# ---------------------------------------------------------------------------
# Si dos hilos leen y escriben la misma variable a la vez, se pisan
# y se pierden datos. Esto se llama "race condition" (condición de carrera).
#
# Un Lock (candado) deja que solo UN hilo entre a la vez a esa parte.

saldo = 0
candado = threading.Lock()


def sumar_sin_lock():
    global saldo
    valor = saldo        # 1. leo el saldo
    time.sleep(0.01)     # 2. mientras tanto otro hilo también lee el mismo valor
    saldo = valor + 1    # 3. escribo -> piso lo que escribió el otro


def sumar_con_lock():
    global saldo
    # 'with candado' -> cierro el candado; otros hilos esperan aquí.
    # Al salir del bloque se abre solo.
    with candado:
        valor = saldo
        time.sleep(0.01)
        saldo = valor + 1


def ejemplo_lock():
    global saldo
    print("\n--- Ejemplo con Lock (10 hilos suman 1) ---")

    saldo = 0
    hilos = [threading.Thread(target=sumar_sin_lock) for _ in range(10)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    print(f"  Sin Lock: saldo = {saldo}  (debería ser 10, se perdieron sumas)")

    saldo = 0
    hilos = [threading.Thread(target=sumar_con_lock) for _ in range(10)]
    for h in hilos:
        h.start()
    for h in hilos:
        h.join()
    print(f"  Con Lock: saldo = {saldo}  (correcto)")


# ---------------------------------------------------------------------------
# 4) La forma fácil y recomendada: ThreadPoolExecutor
# ---------------------------------------------------------------------------
# Un "pool" es un grupo fijo de hilos que se reparten el trabajo.
# - max_workers=2 -> máximo 2 hilos a la vez (como el Semaphore de asyncio).
# - map() devuelve los resultados EN ORDEN (como gather).
# - 'with' espera a que todo termine y cierra los hilos solo.
def ejemplo_pool():
    print("\n--- Ejemplo con ThreadPoolExecutor (máx 2 hilos) ---")
    inicio = time.perf_counter()

    archivos = ["a.txt", "b.txt", "c.txt", "d.txt"]

    with ThreadPoolExecutor(max_workers=2) as pool:
        # map(función, lista) -> llama descargar(archivo, 1) para cada archivo
        resultados = list(pool.map(lambda a: descargar(a, 1), archivos))

    print("  Resultados:", resultados)
    # 4 archivos / 2 hilos = 2 tandas de 1 s
    print(f"Tardó: {time.perf_counter() - inicio:.1f} s  (≈2 s)")


# ---------------------------------------------------------------------------
# PUNTO DE ENTRADA
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Aquí no hace falta asyncio.run: es código normal.
    ejemplo_secuencial()
    ejemplo_threads()
    ejemplo_lock()
    ejemplo_pool()


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# threading.Thread(target=f, args=(x,))  -> crea un hilo
# hilo.start()                           -> lo arranca
# hilo.join()                            -> espera a que termine
# threading.Lock() + with candado:       -> solo 1 hilo a la vez en esa parte
# ThreadPoolExecutor(max_workers=n)      -> grupo de n hilos (recomendado)
# pool.map(f, lista)                     -> resultados en orden
#
# ¿Cuándo usar threading? -> Esperas (red, archivos) con código NO async.
# ¿Cuándo NO?             -> Cálculos pesados de CPU (por el GIL de Python
#                            solo corre 1 hilo de Python a la vez).
#                            Ahí usa multiprocessing.
