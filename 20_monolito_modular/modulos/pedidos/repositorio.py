"""PRIVADO: los datos de pedidos solo los toca el módulo pedidos."""

from pydantic import BaseModel


class Pedido(BaseModel):
    id: int
    cliente: str
    producto: str  # copio el nombre: así no dependo de la tabla de productos
    cantidad: int
    total: int


_pedidos: list[Pedido] = []


def guardar(cliente: str, producto: str, cantidad: int, total: int) -> Pedido:
    pedido = Pedido(
        id=len(_pedidos) + 1,
        cliente=cliente,
        producto=producto,
        cantidad=cantidad,
        total=total,
    )
    _pedidos.append(pedido)
    return pedido


def listar() -> list[Pedido]:
    return _pedidos
