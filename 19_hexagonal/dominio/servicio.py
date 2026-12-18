"""
LAS REGLAS. Mira los imports: solo cosas de 'dominio'.
Ni FastAPI, ni pydantic, ni SQLite.
"""

from dominio.errores import ProductoNoEncontrado, SinStock
from dominio.modelos import Producto, Ticket
from dominio.puertos import RepositorioProductos


class ProductoServicio:
    # Pide el PUERTO (la interfaz), no una clase concreta.
    # Esta es LA diferencia con la carpeta 18.
    def __init__(self, repo: RepositorioProductos):
        self.repo = repo

    def obtener(self, id: int) -> Producto:
        producto = self.repo.buscar(id)
        if producto is None:
            raise ProductoNoEncontrado(f"No existe el producto {id}")
        return producto

    def comprar(self, id: int, cantidad: int) -> Ticket:
        # El dominio se protege solo: la consola no tiene pydantic
        if cantidad <= 0:
            raise ValueError("La cantidad debe ser mayor que 0")

        producto = self.obtener(id)
        # (En una app real, leer y guardar van en una transacción)
        if cantidad > producto.stock:
            raise SinStock(f"Pediste {cantidad} y quedan {producto.stock}")

        total = producto.precio * cantidad
        if cantidad >= 10:  # desde 10 unidades, 10% de descuento
            total = total * 90 // 100

        producto.stock -= cantidad
        self.repo.guardar(producto)
        return Ticket(producto=producto.nombre, cantidad=cantidad, total=total)
