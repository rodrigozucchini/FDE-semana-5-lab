from compartido.eventos import publicar
from modulos import productos  # la PUERTA de productos

from . import repositorio
from .eventos import PedidoCreado
from .repositorio import Pedido

# ❌ PROHIBIDO: saltarse la puerta y tocar lo de adentro
#    from modulos.productos.repositorio import guardar


def crear(cliente: str, producto_id: int, cantidad: int) -> Pedido:
    # 1) LLAMADA: necesito la respuesta para seguir (¿hay stock?)
    producto = productos.descontar_stock(producto_id, cantidad)

    pedido = repositorio.guardar(
        cliente, producto.nombre, cantidad, producto.precio * cantidad
    )

    # 2) EVENTO: aviso y sigo. No sé (ni me importa) quién escucha.
    publicar(PedidoCreado(pedido.id, pedido.cliente, pedido.total))
    return pedido


def listar() -> list[Pedido]:
    return repositorio.listar()
