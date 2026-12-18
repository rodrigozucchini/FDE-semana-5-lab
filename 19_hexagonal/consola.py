"""
OTRA ENTRADA: las mismas reglas, pero desde la consola.
Sin FastAPI y guardando en memoria. El dominio es EXACTAMENTE el mismo.

Ejecutar:  python consola.py 10     (compra 10 teclados)
"""

import sys

from adaptadores.salida_memoria import ProductosMemoria
from dominio.errores import SinStock
from dominio.servicio import ProductoServicio

servicio = ProductoServicio(ProductosMemoria())

# sys.argv -> lo que escribes después de "python consola.py"
cantidad = int(sys.argv[1]) if len(sys.argv) > 1 else 1

try:
    ticket = servicio.comprar(1, cantidad)
    print(f"Compraste {ticket.cantidad} x {ticket.producto}: ${ticket.total}")
except (SinStock, ValueError) as e:
    # En la API SinStock es un 409. Aquí es un mensaje.
    print(f"No se pudo: {e}")
