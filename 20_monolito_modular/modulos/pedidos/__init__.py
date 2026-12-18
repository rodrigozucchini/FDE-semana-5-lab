"""LA PUERTA del módulo pedidos."""

from .eventos import PedidoCreado
from .router import router

__all__ = ["router", "PedidoCreado"]
