"""
ASYNC / AWAIT / ASYNCIO EN PYTHON - Guía simple
================================================

¿Qué problema resuelve?
-----------------------
Cuando un programa ESPERA algo (una respuesta de internet, leer un archivo,
una base de datos...), normalmente se queda bloqueado sin hacer nada.

Con asyncio, mientras una tarea espera, Python aprovecha ese tiempo
para avanzar con OTRA tarea. Todo en un solo hilo.

Conceptos clave:
- async def   -> define una "corrutina" (una función que se puede pausar).
- await       -> "pausa aquí hasta que esto termine, y mientras tanto
                  deja que otras tareas trabajen".
- asyncio     -> la librería que maneja el "event loop" (el organizador
                  que decide qué tarea corre en cada momento).

Ejecutar:  python async_basico.py
"""

import asyncio

# 'time' es una librería estándar de Python para trabajar con el tiempo.
# Aquí la usamos SOLO para medir cuánto tarda cada ejemplo.
#
# time.perf_counter() devuelve un número (en segundos) de un "cronómetro"
# muy preciso. El número por sí solo no significa nada (no es la hora),
# lo útil es RESTAR dos lecturas:
#
#     inicio = time.perf_counter()          # pulso el cronómetro
#     ... hago algo ...
#     fin = time.perf_counter()             # lo vuelvo a mirar
#     print(fin - inicio)                   # segundos que pasaron
#
# ¿Por qué perf_counter y no time.time()?
# - time.time() da la hora del reloj del sistema, que puede cambiar
#   (ajustes de hora, sincronización...) y es menos preciso.
# - perf_counter() nunca va hacia atrás y es el recomendado para medir
#   duraciones.
import time


# ---------------------------------------------------------------------------
# 1) Una corrutina básica
# ---------------------------------------------------------------------------
# 'async def' crea una corrutina. Llamarla NO la ejecuta todavía:
# devuelve un objeto corrutina que hay que "esperar" con await.
async def saludar(nombre: str) -> str:
    print(f"Hola {nombre}, empiezo...")
    # asyncio.sleep simula una espera (ej: una petición a internet).
    # OJO: nunca uses time.sleep() dentro de async, bloquea todo.
    await asyncio.sleep(1)
    print(f"Listo {nombre}!")
    return f"saludo para {nombre}"


# ---------------------------------------------------------------------------
# 2) Ejecutar tareas UNA DETRÁS DE OTRA (secuencial)
# ---------------------------------------------------------------------------
async def ejemplo_secuencial():
    print("\n--- Ejemplo SECUENCIAL ---")
    inicio = time.perf_counter()  # arranco el cronómetro

    # Cada await espera a que termine antes de seguir.
    await saludar("Ana")    # 1 segundo
    await saludar("Luis")   # 1 segundo más

    # Tiempo actual - tiempo inicial = segundos transcurridos.
    # ':.1f' formatea el número con 1 decimal (ej: 2.0).
    print(f"Tardó: {time.perf_counter() - inicio:.1f} s  (≈2 s)")


# ---------------------------------------------------------------------------
# 3) Ejecutar tareas AL MISMO TIEMPO con asyncio.gather
# ---------------------------------------------------------------------------
async def ejemplo_concurrente():
    print("\n--- Ejemplo CONCURRENTE (gather) ---")
    inicio = time.perf_counter()  # arranco el cronómetro otra vez

    # gather lanza todas las corrutinas a la vez y espera a que
    # terminen TODAS. Devuelve una lista con los resultados en orden.
    resultados = await asyncio.gather(
        saludar("Ana"),
        saludar("Luis"),
        saludar("Marta"),
    )

    print("Resultados:", resultados)
    print(f"Tardó: {time.perf_counter() - inicio:.1f} s  (≈1 s, no 3!)")


# ---------------------------------------------------------------------------
# 4) Crear tareas con asyncio.create_task
# ---------------------------------------------------------------------------
# create_task programa la corrutina para que empiece YA en segundo plano.
# Puedes seguir haciendo otras cosas y hacer await más tarde.
async def descargar(archivo: str, segundos: float) -> str:
    print(f"  Descargando {archivo}...")
    await asyncio.sleep(segundos)
    print(f"  {archivo} descargado")
    return archivo


async def ejemplo_tasks():
    print("\n--- Ejemplo con create_task ---")

    # Las tareas empiezan a correr en cuanto el loop tenga ocasión.
    tarea1 = asyncio.create_task(descargar("foto.jpg", 2))
    tarea2 = asyncio.create_task(descargar("video.mp4", 1))

    print("  Mientras tanto hago otra cosa...")
    await asyncio.sleep(0.5)
    print("  ...sigo trabajando")

    # Ahora sí, esperamos los resultados.
    r1 = await tarea1
    r2 = await tarea2
    print(f"  Terminadas: {r1}, {r2}")


# ---------------------------------------------------------------------------
# 5) Límite de tiempo con asyncio.wait_for (timeout)
# ---------------------------------------------------------------------------
async def ejemplo_timeout():
    print("\n--- Ejemplo con timeout ---")
    try:
        # Si tarda más de 1 segundo, se cancela y lanza TimeoutError.
        await asyncio.wait_for(descargar("archivo_gigante.zip", 5), timeout=1)
    except asyncio.TimeoutError:
        print("  ¡Tardó demasiado! Cancelado.")


# ---------------------------------------------------------------------------
# 6) Limitar cuántas tareas corren a la vez con asyncio.Semaphore
# ---------------------------------------------------------------------------
# Un semáforo es como un portero con N entradas: solo deja pasar N tareas
# a la vez. Las demás esperan hasta que una salga.
# Útil para no saturar una API o servidor con demasiadas peticiones.
async def descargar_con_limite(semaforo: asyncio.Semaphore, n: int) -> int:
    # 'async with' pide una entrada; si no hay, espera aquí.
    # Al salir del bloque, la entrada se libera automáticamente.
    async with semaforo:
        print(f"  Entra tarea {n}")
        await asyncio.sleep(1)
        print(f"  Sale tarea {n}")
        return n


async def ejemplo_semaforo():
    print("\n--- Ejemplo con Semaphore (máx 2 a la vez) ---")
    inicio = time.perf_counter()

    semaforo = asyncio.Semaphore(2)  # solo 2 tareas a la vez

    # Lanzamos 6 tareas, pero el semáforo solo deja correr 2 juntas.
    await asyncio.gather(*(descargar_con_limite(semaforo, i) for i in range(1, 7)))

    # 6 tareas / 2 a la vez = 3 tandas de 1 s
    print(f"Tardó: {time.perf_counter() - inicio:.1f} s  (≈3 s)")


# ---------------------------------------------------------------------------
# PUNTO DE ENTRADA
# ---------------------------------------------------------------------------
# Una corrutina "principal" que llama a todos los ejemplos.
async def main():
    await ejemplo_secuencial()
    await ejemplo_concurrente()
    await ejemplo_tasks()
    await ejemplo_timeout()
    await ejemplo_semaforo()


if __name__ == "__main__":
    # asyncio.run() crea el event loop, ejecuta main() y lo cierra.
    # Es la forma estándar de arrancar código async desde código normal.
    asyncio.run(main())


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# async def f():          -> define una corrutina
# await algo              -> espera sin bloquear a las demás tareas
# asyncio.run(main())     -> arranca el programa async
# asyncio.gather(a, b)    -> ejecuta varias a la vez y junta resultados
# asyncio.create_task(c)  -> lanza una tarea en segundo plano
# asyncio.wait_for(c, t)  -> igual que await pero con tiempo límite
# asyncio.sleep(s)        -> espera async (NUNCA time.sleep en async)
# asyncio.Semaphore(n)    -> máximo n tareas a la vez (async with semaforo:)
#
# ¿Cuándo usar async?  -> Cuando hay muchas ESPERAS (red, disco, APIs).
# ¿Cuándo NO?          -> Cálculos pesados de CPU (ahí usa multiprocessing).
