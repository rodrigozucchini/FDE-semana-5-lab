"""
LA PUERTA del módulo productos.
Lo que está aquí se puede usar desde afuera. El resto es PRIVADO.
"""

from .router import router
from .servicio import ProductoNoEncontrado, SinStock, descontar_stock

# __all__ -> la lista oficial de lo público (≈ exports de un @Module)
__all__ = ["router", "descontar_stock", "ProductoNoEncontrado", "SinStock"]
