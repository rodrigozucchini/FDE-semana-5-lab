"""
LA VENTAJA DE LAS CAPAS: probar las reglas sin servidor y sin base.

Ejecutar:  python probar_servicio.py
"""

from errores import SinStock
from esquemas import Producto
from servicio import ProductoServicio


# Un repositorio FALSO: mismos métodos, pero sin base de datos
class RepoFalso:
    def __init__(self):
        self.producto = Producto(id=1, nombre="Mouse", precio=50, stock=15)

    def buscar(self, id: int) -> Producto | None:
        return self.producto if id == 1 else None

    def guardar_stock(self, id: int, stock: int) -> None:
        self.producto.stock = stock


# assert -> si la condición es falsa, el programa se detiene con un error
servicio = ProductoServicio(RepoFalso())
assert servicio.comprar(1, 2).total == 100
print("OK: 2 unidades, sin descuento")

assert servicio.comprar(1, 10).total == 450
print("OK: 10 unidades, 10% de descuento")

assert servicio.obtener(1).stock == 3
print("OK: el stock bajó de 15 a 3")

try:
    servicio.comprar(1, 4)
except SinStock as e:
    print(f"OK: no deja comprar de más ({e})")
else:
    raise AssertionError("debió lanzar SinStock")
