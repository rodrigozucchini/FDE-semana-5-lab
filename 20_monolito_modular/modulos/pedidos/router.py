from fastapi import APIRouter
from pydantic import BaseModel, Field

from . import servicio
from .repositorio import Pedido

router = APIRouter(prefix="/pedidos", tags=["pedidos"])


class PedidoNuevo(BaseModel):
    cliente: str
    producto_id: int
    cantidad: int = Field(gt=0)


@router.post("", status_code=201)
def crear(datos: PedidoNuevo) -> Pedido:
    return servicio.crear(datos.cliente, datos.producto_id, datos.cantidad)


@router.get("")
def listar() -> list[Pedido]:
    return servicio.listar()
