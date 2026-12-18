"""
FASTAPI: MIDDLEWARES - Guía simple
==================================

¿Qué es un middleware?
----------------------
Código que se ejecuta en TODAS las peticiones, ANTES y DESPUÉS de la ruta.
Es como una capa que envuelve a tu app:

    petición -> [middleware: antes] -> ruta -> [middleware: después] -> respuesta

Sirve para cosas que no son de una ruta concreta sino de TODAS:
medir tiempos, logs, añadir headers, CORS, comprimir, bloquear...

En Nest: se parece a un Middleware + un Interceptor juntos
(puede tocar la petición ANTES y la respuesta DESPUÉS).

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

import logging
import time
import uuid

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger("api")

app = FastAPI(title="Middlewares")


# ===========================================================================
# 1) Middleware básico: medir cuánto tarda cada petición
# ===========================================================================
# @app.middleware("http") -> esta función se ejecuta en TODAS las peticiones.
# - request:   la petición que llega
# - call_next: "sigue adelante" -> ejecuta el resto (otros middlewares + ruta)
#              y devuelve la respuesta.
#
# Nest:
#   @Injectable() class TiempoMiddleware implements NestMiddleware {
#     use(req, res, next) { ...; next(); }
#   }
@app.middleware("http")
async def medir_tiempo(request: Request, call_next):
    inicio = time.perf_counter()          # ANTES de la ruta

    response = await call_next(request)   # aquí se ejecuta la ruta

    duracion = time.perf_counter() - inicio   # DESPUÉS de la ruta
    # Añadimos un header a la respuesta con el tiempo
    response.headers["X-Tiempo"] = f"{duracion * 1000:.1f}ms"
    return response


# ===========================================================================
# 2) Request ID: un identificador único por petición + guardar datos
# ===========================================================================
# request.state -> una "mochila" donde guardar datos para usarlos
# más adelante en la ruta (≈ req.algo = ... en Express/Nest).
@app.middleware("http")
async def request_id(request: Request, call_next):
    # Si el cliente manda uno, lo usamos; si no, creamos uno nuevo.
    rid = request.headers.get("X-Request-ID", str(uuid.uuid4())[:8])
    request.state.request_id = rid        # la ruta lo podrá leer

    response = await call_next(request)

    response.headers["X-Request-ID"] = rid  # se lo devolvemos al cliente
    return response


# ===========================================================================
# 3) Middleware que CORTA la petición (no llama a call_next)
# ===========================================================================
# Si no llamas a call_next, la ruta NUNCA se ejecuta: respondes tú.
# Ejemplo: modo mantenimiento.
MODO_MANTENIMIENTO = False


@app.middleware("http")
async def mantenimiento(request: Request, call_next):
    if MODO_MANTENIMIENTO and request.url.path != "/health":
        return JSONResponse(
            status_code=503,
            content={"error": "estamos en mantenimiento, vuelve luego"},
        )
    return await call_next(request)


# ===========================================================================
# 4) Middleware como CLASE (≈ class X implements NestMiddleware)
# ===========================================================================
# Útil si necesitas configuración (parámetros en el __init__).
class LogMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, prefijo: str = "LOG"):
        super().__init__(app)
        self.prefijo = prefijo

    # dispatch hace lo mismo que la función de los ejemplos anteriores
    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)
        logger.info(
            f"[{self.prefijo}] {request.method} {request.url.path} -> {response.status_code}"
        )
        return response


# Las clases se registran con add_middleware (los parámetros van después)
app.add_middleware(LogMiddleware, prefijo="API")


# ===========================================================================
# 5) Middlewares que YA VIENEN con FastAPI
# ===========================================================================

# GZip: comprime las respuestas grandes (≈ app.use(compression()))
# minimum_size -> solo comprime si la respuesta pesa más de 1000 bytes
app.add_middleware(GZipMiddleware, minimum_size=1000)

# CORS: deja que un frontend en OTRO dominio llame a tu API.
# Sin esto, el navegador bloquea las peticiones desde http://localhost:3000
# (≈ app.enableCors({ origin: [...] }) en Nest)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # quién puede llamar ("*" = todos)
    allow_methods=["*"],                      # GET, POST, PUT...
    allow_headers=["*"],                      # headers permitidos
    allow_credentials=True,                   # permitir cookies
)
# Hay más: TrustedHostMiddleware, HTTPSRedirectMiddleware...


# ===========================================================================
# 6) El ORDEN importa
# ===========================================================================
# El ÚLTIMO que añades es el PRIMERO que se ejecuta (el de más afuera).
# Es como una cebolla:
#
#   CORS ( GZip ( Log ( mantenimiento ( request_id ( medir_tiempo ( RUTA ))))))
#
# Por eso CORS va al final del código: así es el primero en recibir la
# petición (tiene que responder a las peticiones OPTIONS del navegador).


# ===========================================================================
# Rutas de prueba
# ===========================================================================
@app.get("/")
def inicio(request: Request):
    # Leemos lo que guardó el middleware request_id en la "mochila"
    return {"mensaje": "hola", "request_id": request.state.request_id}


@app.get("/lento")
def lento():
    time.sleep(0.3)   # para ver el X-Tiempo más alto
    return {"mensaje": "tardé un poco"}


@app.get("/grande")
def grande():
    # Respuesta grande -> GZip la comprime
    return {"datos": ["x" * 100] * 100}


@app.get("/health")
def health():
    return {"ok": True}


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# @app.middleware("http")                -> middleware como función
#   async def m(request, call_next):
#       ... antes ...
#       response = await call_next(request)
#       ... después ...
#       return response
# request.state.x = valor                -> pasar datos a la ruta
# return JSONResponse(...) sin call_next -> cortar la petición
# class M(BaseHTTPMiddleware) + dispatch -> middleware como clase
# app.add_middleware(Clase, param=...)   -> registrar una clase
# CORSMiddleware / GZipMiddleware        -> vienen incluidos
# Orden: el último añadido se ejecuta primero
