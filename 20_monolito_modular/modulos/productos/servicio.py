# El punto (.repositorio) significa "de MI módulo" (≈ './repositorio')
from . import repositorio
from .repositorio import Producto


class ProductoNoEncontrado(Exception):
    pass


class SinStock(Exception):
    pass


def obtener(id: int) -> Producto:
    producto = repositorio.buscar(id)
    if producto is None:
        raise ProductoNoEncontrado(f"No existe el producto {id}")
    return producto


def descontar_stock(id: int, cantidad: int) -> Producto:
    producto = obtener(id)
    if cantidad > producto.stock:
        raise SinStock(f"Pediste {cantidad} y quedan {producto.stock}")
    producto.stock -= cantidad
    repositorio.guardar(producto)
    return producto
