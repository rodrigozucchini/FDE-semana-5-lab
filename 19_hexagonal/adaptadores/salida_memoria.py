"""
ADAPTADOR DE SALIDA: cumple el MISMO puerto, con un diccionario.
Sirve para pruebas y para la consola.
"""

from dominio.modelos import Producto


class ProductosMemoria:
    def __init__(self):
        self.productos = {1: Producto(id=1, nombre="Teclado", precio=100, stock=20)}

    def buscar(self, id: int) -> Producto | None:
        return self.productos.get(id)

    def guardar(self, producto: Producto) -> None:
        self.productos[producto.id] = producto
