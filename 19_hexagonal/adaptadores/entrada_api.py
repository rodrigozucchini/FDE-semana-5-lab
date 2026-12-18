"""
ADAPTADOR DE ENTRADA: traduce HTTP <-> dominio.
Aquí sí van FastAPI, pydantic y los status.
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from dominio.errores import ProductoNoEncontrado, SinStock
from dominio.modelos import Producto, Ticket
from dominio.servicio import ProductoServicio


class CompraNueva(BaseModel):
    cantidad: int = Field(gt=0)


def crear_app(servicio: ProductoServicio) -> FastAPI:
    app = FastAPI(title="Arquitectura hexagonal")

    # FastAPI sabe convertir las dataclass a JSON
    @app.get("/productos/{id}")
    def obtener(id: int) -> Producto:
        return servicio.obtener(id)

    @app.post("/productos/{id}/comprar", status_code=201)
    def comprar(id: int, compra: CompraNueva) -> Ticket:
        return servicio.comprar(id, compra.cantidad)

    @app.exception_handler(ProductoNoEncontrado)
    def manejar_no_encontrado(request: Request, exc: ProductoNoEncontrado):
        return JSONResponse(status_code=404, content={"detail": str(exc)})

    @app.exception_handler(SinStock)
    def manejar_sin_stock(request: Request, exc: SinStock):
        return JSONResponse(status_code=409, content={"detail": str(exc)})

    return app
