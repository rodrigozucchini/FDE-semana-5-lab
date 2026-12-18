"""
MANEJO DE ERRORES - Guía simple
===============================

Dos partes:
  A) Errores en PYTHON puro: try / except / else / finally / raise.
  B) Errores en FASTAPI: cómo convertir cada error en una respuesta HTTP
     con el MISMO formato siempre (≈ ExceptionFilters de Nest).

Este archivo sirve de dos formas:
  python main.py          -> ejemplos de Python puro (parte A)
  fastapi dev main.py     -> la API (parte B)  ->  /docs
"""

import logging

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

# logging -> escribir mensajes en consola/archivo (≈ Logger de Nest)
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("api")


# ===========================================================================
# PARTE A) ERRORES EN PYTHON PURO
# ===========================================================================
# En JS/TS:  try { } catch (e) { } finally { }
# En Python: try:    except:       finally:      (+ else)

def ejemplos_python():
    print("\n--- 1) try / except ---")
    try:
        resultado = 10 / 0            # esto lanza ZeroDivisionError
    except ZeroDivisionError as e:    # 'as e' -> guardo el error en 'e'
        print(f"  Error capturado: {e}")

    print("\n--- 2) Varios except (del más concreto al más general) ---")
    for valor in ["5", "abc", None]:
        try:
            numero = int(valor)
            print(f"  {valor!r} -> {numero}")
        except ValueError:            # texto que no es número
            print(f"  {valor!r} -> no es un número")
        except TypeError:             # None no se puede convertir
            print(f"  {valor!r} -> tipo incorrecto")

    print("\n--- 3) else y finally ---")
    try:
        numero = int("42")
    except ValueError:
        print("  falló")
    else:
        # else -> SOLO si NO hubo error (no existe en JS)
        print(f"  todo bien: {numero}")
    finally:
        # finally -> SIEMPRE, haya error o no (cerrar archivos, conexiones...)
        print("  finally: me ejecuto siempre")

    print("\n--- 4) raise: lanzar un error (≈ throw) ---")
    def retirar(saldo: float, cantidad: float) -> float:
        if cantidad > saldo:
            raise ValueError(f"saldo insuficiente: tienes {saldo}")
        return saldo - cantidad

    try:
        retirar(100, 500)
    except ValueError as e:
        print(f"  {e}")

    print("\n--- 5) Excepciones propias (≈ class MiError extends Error) ---")
    # Se crean heredando de Exception.
    class SaldoInsuficiente(Exception):
        pass

    try:
        raise SaldoInsuficiente("no te alcanza")
    except SaldoInsuficiente as e:
        print(f"  {type(e).__name__}: {e}")

    print("\n--- 6) Relanzar un error con otro tipo (raise ... from) ---")
    class ConfigError(Exception):
        pass

    try:
        try:
            int("no-es-numero")
        except ValueError as e:
            # 'from e' guarda el error original (útil para depurar)
            raise ConfigError("PUERTO mal configurado") from e
    except ConfigError as e:
        print(f"  {e}  (causa original: {e.__cause__!r})")


# ===========================================================================
# PARTE B) ERRORES EN FASTAPI
# ===========================================================================
app = FastAPI(title="Manejo de errores")

# Objetivo: que TODOS los errores salgan con el MISMO formato:
#   {"error": {"codigo": "NO_ENCONTRADO", "mensaje": "...", "ruta": "/..."}}
# Así el frontend siempre sabe qué esperar.


def respuesta_error(request: Request, status: int, codigo: str, mensaje, detalles=None):
    contenido = {"codigo": codigo, "mensaje": mensaje, "ruta": request.url.path}
    if detalles:
        contenido["detalles"] = detalles
    return JSONResponse(status_code=status, content={"error": contenido})


# ---------------------------------------------------------------------------
# 1) Jerarquía de errores propios (≈ NotFoundException, ConflictException...)
# ---------------------------------------------------------------------------
# Una clase BASE con el status y el código. Las demás heredan de ella.
class AppError(Exception):
    status = 400
    codigo = "ERROR"

    def __init__(self, mensaje: str):
        self.mensaje = mensaje


class NoEncontrado(AppError):     # ≈ NotFoundException
    status = 404
    codigo = "NO_ENCONTRADO"


class Conflicto(AppError):        # ≈ ConflictException
    status = 409
    codigo = "CONFLICTO"


class SinPermiso(AppError):       # ≈ ForbiddenException
    status = 403
    codigo = "SIN_PERMISO"


# UN solo handler para la clase BASE -> captura todas sus hijas.
# (≈ @Catch(HttpException) en un ExceptionFilter de Nest)
@app.exception_handler(AppError)
def manejar_app_error(request: Request, exc: AppError):
    return respuesta_error(request, exc.status, exc.codigo, exc.mensaje)


# ---------------------------------------------------------------------------
# 2) HTTPException con el mismo formato
# ---------------------------------------------------------------------------
# HTTPException es el error "rápido" de FastAPI. También lo lanza FastAPI
# solo, por ejemplo con un 404 de una ruta que no existe o un 405.
# Usamos el de Starlette para capturar también esos automáticos.
@app.exception_handler(StarletteHTTPException)
def manejar_http(request: Request, exc: StarletteHTTPException):
    return respuesta_error(request, exc.status_code, "HTTP_ERROR", exc.detail)


# ---------------------------------------------------------------------------
# 3) Errores de validación (pydantic) con el mismo formato
# ---------------------------------------------------------------------------
@app.exception_handler(RequestValidationError)
def manejar_validacion(request: Request, exc: RequestValidationError):
    detalles = [
        {"campo": ".".join(str(x) for x in e["loc"][1:]), "mensaje": e["msg"]}
        for e in exc.errors()
    ]
    return respuesta_error(request, 422, "VALIDACION", "datos inválidos", detalles)


# ---------------------------------------------------------------------------
# 4) Errores INESPERADOS (bugs) -> 500 sin mostrar detalles internos
# ---------------------------------------------------------------------------
# Captura cualquier Exception que nadie más manejó.
# IMPORTANTE: al cliente NO se le manda el error real (puede tener datos
# internos), solo un mensaje genérico. El detalle va al LOG.
# (≈ un @Catch() sin argumentos en Nest)
@app.exception_handler(Exception)
def manejar_inesperado(request: Request, exc: Exception):
    # exc_info=exc -> escribe el error + el traceback completo (dónde falló)
    logger.error("Error inesperado en %s", request.url.path, exc_info=exc)
    return respuesta_error(request, 500, "ERROR_INTERNO", "algo salió mal")


# ---------------------------------------------------------------------------
# Rutas de prueba
# ---------------------------------------------------------------------------
usuarios = {1: "Ana"}


@app.get("/usuarios/{id}")
def obtener_usuario(id: int):
    if id not in usuarios:
        raise NoEncontrado(f"no existe el usuario {id}")     # -> 404
    return {"id": id, "nombre": usuarios[id]}


@app.post("/usuarios")
def crear_usuario(nombre: str):
    if nombre in usuarios.values():
        raise Conflicto(f"el usuario {nombre} ya existe")     # -> 409
    nuevo_id = max(usuarios) + 1
    usuarios[nuevo_id] = nombre
    return {"id": nuevo_id, "nombre": nombre}


@app.delete("/usuarios/{id}")
def borrar_usuario(id: int):
    raise SinPermiso("solo un admin puede borrar")             # -> 403


@app.get("/rapido")
def rapido():
    # HTTPException directo: útil para casos simples
    raise HTTPException(status_code=418, detail="soy una tetera")


@app.get("/bug")
def bug():
    # Un error que NO esperábamos (bug) -> 500 genérico
    lista = []
    return lista[5]   # IndexError


if __name__ == "__main__":
    ejemplos_python()


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# Python:
#   try: ... except Tipo as e: ... else: ... finally: ...
#   raise ValueError("msg")             -> lanzar (≈ throw)
#   class MiError(Exception): pass      -> error propio
#   raise Nuevo("msg") from e           -> relanzar guardando la causa
# FastAPI:
#   class AppError(Exception) + hijas   -> jerarquía de errores propios
#   @app.exception_handler(AppError)    -> un handler para todas las hijas
#   @app.exception_handler(StarletteHTTPException) -> HTTPException + 404/405 automáticos
#   @app.exception_handler(RequestValidationError) -> errores de pydantic
#   @app.exception_handler(Exception)   -> bugs -> 500 genérico + log
