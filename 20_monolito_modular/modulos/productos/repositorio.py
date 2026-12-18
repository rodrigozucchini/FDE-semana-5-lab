"""PRIVADO: los datos de productos solo los toca el módulo productos."""

from pydantic import BaseModel


class Producto(BaseModel):
    id: int
    nombre: str
    precio: int
    stock: int


# En memoria para que sea simple. En una app real: la tabla 'productos'.
_productos = {1: Producto(id=1, nombre="Teclado", precio=100, stock=20)}


def buscar(id: int) -> Producto | None:
    return _productos.get(id)


def guardar(producto: Producto) -> None:
    _productos[producto.id] = producto
