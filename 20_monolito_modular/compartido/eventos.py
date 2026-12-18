"""
EVENTOS: un módulo avisa "pasó esto" sin saber quién escucha.
(≈ EventEmitter de Nest: emit y @OnEvent)
"""

import logging
from collections.abc import Callable

logger = logging.getLogger("eventos")

# Tipo de evento -> funciones que lo escuchan
oyentes: dict[type, list[Callable]] = {}


def escuchar(tipo: type, funcion: Callable) -> None:
    oyentes.setdefault(tipo, []).append(funcion)


def publicar(evento: object) -> None:
    for funcion in oyentes.get(type(evento), []):
        try:
            funcion(evento)
        except Exception:
            # Si falla el aviso, el pedido sigue siendo válido
            logger.exception("Falló un oyente de %s", type(evento).__name__)
