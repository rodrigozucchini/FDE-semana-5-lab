"""
FASTAPI: BACKGROUND TASKS - Guía simple
=======================================

¿Qué es una background task?
----------------------------
Una función que se ejecuta DESPUÉS de enviar la respuesta.
El usuario no espera a que termine.

    petición -> ruta -> RESPUESTA al usuario -> [tarea de fondo]

Sirve para cosas lentas que el usuario no necesita esperar:
mandar un email, escribir un log, generar un PDF...

En Nest: no viene algo igual. Se suele lanzar la promesa sin await
o usar una cola como BullMQ.

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
           y mira los mensajes en la consola
"""

import logging
import time

from fastapi import BackgroundTasks, Depends, FastAPI

logger = logging.getLogger("uvicorn.error")  # el log que ya muestra uvicorn

app = FastAPI(title="Background Tasks")


# ===========================================================================
# Las tareas: funciones normales
# ===========================================================================
# Con 'def' normal, FastAPI la ejecuta en otro HILO (carpeta 02),
# así que time.sleep no bloquea la app.
# Con 'async def' habría que usar await asyncio.sleep (carpeta 01).
def enviar_email(email: str, mensaje: str):
    logger.info(f"  enviando email a {email}...")
    time.sleep(2)  # simula lo que tarda el servidor de correo
    logger.info(f"  email enviado a {email}: {mensaje}")


def guardar_log(texto: str):
    logger.info(f"  log guardado: {texto}")


# ===========================================================================
# 1) SIN background: el usuario espera los 2 segundos
# ===========================================================================
@app.post("/registro-lento")
def registro_lento(email: str):
    enviar_email(email, "bienvenido")
    return {"mensaje": "registrado"}


# ===========================================================================
# 2) CON background: responde al instante
# ===========================================================================
# Pides un parámetro de tipo BackgroundTasks y FastAPI te lo da solo.
@app.post("/registro")
def registro(email: str, tareas: BackgroundTasks):
    # add_task(función, argumentos...) -> la función va SIN paréntesis.
    # Esto NO la ejecuta: la apunta para después de responder.
    tareas.add_task(enviar_email, email, "bienvenido")
    return {"mensaje": "registrado"}


# ===========================================================================
# 3) Varias tareas: van EN ORDEN, una detrás de otra
# ===========================================================================
# OJO: si una falla, las siguientes NO se ejecutan.
@app.post("/compra")
def compra(email: str, tareas: BackgroundTasks):
    tareas.add_task(guardar_log, f"compra de {email}")        # primero
    tareas.add_task(enviar_email, email, "gracias por tu compra")  # después
    return {"mensaje": "compra hecha"}


# ===========================================================================
# 4) Tareas desde un Depends (carpeta 06)
# ===========================================================================
# Se juntan con las de la ruta en la misma lista.
def registrar_visita(tareas: BackgroundTasks):
    tareas.add_task(guardar_log, "alguien visitó la página")


@app.get("/pagina", dependencies=[Depends(registrar_visita)])
def pagina():
    return {"mensaje": "hola"}


# ===========================================================================
# 5) Cuando una tarea falla
# ===========================================================================
# La respuesta YA se envió: el usuario ve un 200 y no se entera.
# Por eso conviene capturar el error dentro de la tarea y apuntarlo.
def tarea_que_falla():
    try:
        raise RuntimeError("el servidor de correo no responde")
    except Exception as e:
        logger.error(f"  falló la tarea: {e}")


@app.post("/falla")
def falla(tareas: BackgroundTasks):
    tareas.add_task(tarea_que_falla)
    return {"mensaje": "todo bien (aunque la tarea falle)"}


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# def ruta(tareas: BackgroundTasks)   -> pedir la lista de tareas
# tareas.add_task(f, arg1, arg2)      -> apuntar f para después de responder
# varias add_task                     -> en orden; si una falla, se corta
# try/except dentro de la tarea       -> el usuario no se entera del error
