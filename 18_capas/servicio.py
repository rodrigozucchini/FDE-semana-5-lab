"""
CAPA 2: SERVICIO (≈ Service)
Las reglas del negocio. Aquí NO hay HTTP (ni status, ni Request) ni SQL.
"""

from errores import ProductoNoEncontrado, SinStock
from esquemas import Producto, Ticket
from repositorio import ProductoRepositorio


class ProductoServicio:
    # Recibe el repositorio desde afuera, no lo crea él.
    # Así en las pruebas le puedo pasar uno falso.
    def __init__(self, repo: ProductoRepositorio):
        self.repo = repo

    def obtener(self, id: int) -> Producto:
        producto = self.repo.buscar(id)
        if producto is None:
            raise ProductoNoEncontrado(f"No existe el producto {id}")
        return producto

    def comprar(self, id: int, cantidad: int) -> Ticket:
        producto = self.obtener(id)

        # Regla 1: no se vende más de lo que hay
        # (En una app real, leer y descontar van en una transacción, para
        # que dos compras a la vez no se lleven el mismo stock.)
        if cantidad > producto.stock:
            raise SinStock(f"Pediste {cantidad} y quedan {producto.stock}")

        # Regla 2: desde 10 unidades, 10% de descuento
        total = producto.precio * cantidad
        if cantidad >= 10:
            total = total * 90 // 100

        self.repo.guardar_stock(id, producto.stock - cantidad)
        return Ticket(producto=producto.nombre, cantidad=cantidad, total=total)
