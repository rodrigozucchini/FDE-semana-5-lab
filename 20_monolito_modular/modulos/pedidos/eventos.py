"""Lo que pedidos le cuenta al resto de la app."""

from dataclasses import dataclass


@dataclass
class PedidoCreado:
    pedido_id: int
    cliente: str
    total: int
