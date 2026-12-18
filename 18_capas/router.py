"""
CAPA 1: ROUTER (≈ Controller)
Recibe la petición, llama al servicio y devuelve la respuesta.
Aquí NO hay reglas ni SQL.
"""

from typing import Annotated

from fastapi import APIRouter, Depends

from esquemas import CompraNueva, Producto, Ticket
from repositorio import ProductoRepositorio
from servicio import ProductoServicio

router = APIRouter(prefix="/productos", tags=["productos"])


# Arma la cadena: el servicio recibe su repositorio.
# (En Nest esto lo hace solo el @Module con sus providers.)
def obtener_servicio() -> ProductoServicio:
    return ProductoServicio(ProductoRepositorio())


Servicio = Annotated[ProductoServicio, Depends(obtener_servicio)]


@router.get("/{id}")
def obtener(id: int, servicio: Servicio) -> Producto:
    return servicio.obtener(id)


@router.post("/{id}/comprar", status_code=201)
def comprar(id: int, compra: CompraNueva, servicio: Servicio) -> Ticket:
    return servicio.comprar(id, compra.cantidad)
