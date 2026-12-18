from compartido.eventos import escuchar
from modulos.pedidos import PedidoCreado


def enviar_email(evento: PedidoCreado) -> None:
    # Simulado: solo lo muestra en la consola
    print(f"📧 Gracias {evento.cliente}, tu pedido #{evento.pedido_id} "
          f"es de ${evento.total}")


def iniciar() -> None:
    # ≈ @OnEvent('pedido.creado')
    escuchar(PedidoCreado, enviar_email)
