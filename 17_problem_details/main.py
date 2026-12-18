"""
DISEÑO DE APIS: ERRORES CON PROBLEM DETAILS - Guía simple
=========================================================

¿Qué problema resuelve?
-----------------------
Cada API inventa su formato de error:
    {"error": "..."}    {"message": "..."}    {"detail": "..."}
y el cliente tiene que aprender uno distinto cada vez.

PROBLEM DETAILS es el formato ESTÁNDAR (RFC 9457). Siempre estos campos:
    type      qué tipo de error es (una URL que lo identifica)
    title     el error en pocas palabras (siempre igual para ese tipo)
    status    el código HTTP
    detail    qué pasó ESTA vez
    instance  dónde pasó

Es lo mismo que la carpeta 10 (un formato para todo), pero en vez de uno
inventado por nosotros, usamos el estándar.

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

import logging
from http import HTTPStatus

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger("api")

app = FastAPI(title="Problem Details")


# ===========================================================================
# 1) UNA función que arma todas las respuestas de error
# ===========================================================================
def problema(
    request: Request,
    status: int,
    detail: str,
    type: str = "about:blank",  # "nada especial, mira el status"
    title: str | None = None,
    headers: dict | None = None,
    **extras,                   # el estándar permite agregar campos propios
) -> JSONResponse:
    return JSONResponse(
        status_code=status,
        content={
            "type": type,
            "title": title or HTTPStatus(status).phrase,  # 404 -> "Not Found"
            "status": status,
            "detail": detail,
            "instance": request.url.path,
            **extras,
        },
        headers=headers,
        # Le dice al cliente: "esto es un error estándar"
        media_type="application/problem+json",
    )


# ===========================================================================
# 2) Errores propios: cada clase es un TIPO de error
# ===========================================================================
class AppError(Exception):
    status = 400
    type = "about:blank"
    title: str | None = None

    def __init__(self, detail: str, **extras):
        self.detail = detail
        self.extras = extras


class ProductoNoEncontrado(AppError):
    status = 404
    type = "https://mi-api.com/errores/producto-no-encontrado"
    title = "Producto no encontrado"


class SinStock(AppError):
    status = 409
    type = "https://mi-api.com/errores/sin-stock"
    title = "No hay stock suficiente"


# ===========================================================================
# 3) Los handlers: TODO error sale con el mismo formato
# ===========================================================================
@app.exception_handler(AppError)  # los nuestros (y todas sus hijas)
def manejar_app_error(request: Request, exc: AppError):
    return problema(
        request, exc.status, exc.detail, exc.type, exc.title, **exc.extras
    )


@app.exception_handler(StarletteHTTPException)  # HTTPException, 404 y 405
def manejar_http(request: Request, exc: StarletteHTTPException):
    return problema(request, exc.status_code, exc.detail, headers=exc.headers)


@app.exception_handler(RequestValidationError)  # datos inválidos (pydantic)
def manejar_validacion(request: Request, exc: RequestValidationError):
    return problema(
        request,
        422,
        "Revisa los campos marcados",
        type="https://mi-api.com/errores/validacion",
        title="Datos inválidos",
        # Campo extra: la lista de lo que está mal
        errores=[
            {"campo": ".".join(str(x) for x in e["loc"][1:]), "mensaje": e["msg"]}
            for e in exc.errors()
        ],
    )


@app.exception_handler(Exception)  # bugs: el detalle va al log, NO al cliente
def manejar_inesperado(request: Request, exc: Exception):
    logger.error("Error inesperado en %s", request.url.path, exc_info=exc)
    return problema(request, 500, "Algo salió mal")


# ===========================================================================
# 4) Rutas de prueba
# ===========================================================================
stock = {1: 3}  # producto 1: quedan 3


class Compra(BaseModel):
    producto_id: int
    cantidad: int = Field(gt=0)


@app.post("/compras", status_code=201)
def comprar(compra: Compra) -> Compra:
    id = compra.producto_id
    if id not in stock:
        raise ProductoNoEncontrado(f"No existe el producto {id}")
    if compra.cantidad > stock[id]:
        # 'disponible' es un campo extra: el cliente puede usarlo
        raise SinStock(
            f"Pediste {compra.cantidad} y quedan {stock[id]}", disponible=stock[id]
        )
    stock[id] -= compra.cantidad
    return compra


@app.get("/bug")
def bug():
    return [][5]  # IndexError -> 500 genérico


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# type, title, status, detail, instance -> los 5 campos del estándar
# application/problem+json              -> el Content-Type
# type                                  -> lo que el cliente compara en su if
# detail                                -> texto para personas
# campos extra (disponible, errores)    -> permitidos
