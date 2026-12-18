"""
FASTAPI: LIFESPAN - Guía simple
===============================

¿Qué es el lifespan?
--------------------
Código que se ejecuta UNA vez al ARRANCAR la app y UNA vez al APAGARLA.

    arranca -> [antes del yield] -> atiende peticiones -> [después del yield] -> apaga

Sirve para abrir y cerrar cosas que se comparten en toda la app:
conexión a la base de datos, cliente HTTP, caché, tareas de fondo...

En Nest: onModuleInit() + onApplicationShutdown(), en una sola función.

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
Apagar:    Ctrl+C                ->  mira los mensajes en la consola
"""

import asyncio
from contextlib import asynccontextmanager, suppress

from fastapi import Depends, FastAPI, Request


# ===========================================================================
# 1) Un recurso compartido (simula una base de datos)
# ===========================================================================
class BaseDatos:
    def __init__(self):
        self.conectada = False

    async def conectar(self):
        await asyncio.sleep(0.1)  # simula lo que tarda en conectar
        self.conectada = True
        print("  -> DB conectada")

    async def cerrar(self):
        self.conectada = False
        print("  -> DB cerrada")

    async def buscar_usuarios(self) -> list[str]:
        return ["Ana", "Luis"]


# ===========================================================================
# 2) Una tarea de fondo: corre mientras la app esté viva
# ===========================================================================
async def contar_segundos(app: FastAPI):
    while True:
        await asyncio.sleep(1)
        app.state.segundos += 1


# ===========================================================================
# 3) El lifespan
# ===========================================================================
# @asynccontextmanager convierte la función en algo con "entrada" y "salida".
# El yield separa las dos partes.
@asynccontextmanager
async def lifespan(app: FastAPI):
    # ---------- ARRANQUE (≈ onModuleInit) ----------
    # Hasta que esto termine, la app NO atiende peticiones.
    # Si algo falla aquí, la app no arranca.
    print("Arrancando...")
    db = BaseDatos()
    await db.conectar()

    # app.state -> "mochila" de TODA la app
    # (request.state, de la carpeta 11, es de UNA sola petición)
    app.state.db = db
    app.state.segundos = 0

    # Guardamos la tarea para poder cancelarla al apagar (create_task: carpeta 01)
    tarea = asyncio.create_task(contar_segundos(app))

    try:
        yield  # <- aquí la app está funcionando y atiende peticiones
    finally:
        # ---------- APAGADO (≈ onApplicationShutdown) ----------
        print("Apagando...")
        tarea.cancel()                           # pido que pare
        with suppress(asyncio.CancelledError):   # ignoro el aviso de cancelación
            await tarea                          # espero a que pare
        await db.cerrar()


# Se conecta a la app aquí. Sin esto, el lifespan NO se ejecuta.
app = FastAPI(title="Lifespan", lifespan=lifespan)


# ===========================================================================
# 4) Usar el recurso en las rutas, con Depends (carpeta 06)
# ===========================================================================
# request.app -> la app; de ahí sacamos la DB que abrió el lifespan.
def get_db(request: Request) -> BaseDatos:
    return request.app.state.db


@app.get("/usuarios")
async def listar_usuarios(db: BaseDatos = Depends(get_db)):
    return await db.buscar_usuarios()  # siempre la MISMA conexión


@app.get("/estado")
async def estado(request: Request, db: BaseDatos = Depends(get_db)):
    return {
        "db_conectada": db.conectada,
        "segundos_encendida": request.app.state.segundos,
    }


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# @asynccontextmanager
# async def lifespan(app):
#     ... arrancar ...
#     try:
#         yield
#     finally:
#         ... apagar ...
# FastAPI(lifespan=lifespan)  -> conectarlo a la app
# app.state.x = valor         -> guardar algo para toda la app
# request.app.state.x         -> leerlo en una ruta o en un Depends
