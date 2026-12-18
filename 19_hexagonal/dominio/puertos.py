"""
EL PUERTO: lo que el dominio NECESITA, sin decir cómo se hace.

Protocol ≈ interface de TypeScript. Y como en TypeScript, no hace falta
escribir "implements": si la clase tiene estos métodos, sirve.
"""

from typing import Protocol

from dominio.modelos import Producto


class RepositorioProductos(Protocol):
    # Los "..." significan "sin código": solo se declara la forma
    def buscar(self, id: int) -> Producto | None: ...

    def guardar(self, producto: Producto) -> None: ...
