"""
Los objetos del negocio. Son dataclass (Python puro), no pydantic:
el dominio no depende de ninguna librería.
"""

from dataclasses import dataclass


@dataclass
class Producto:
    id: int
    nombre: str
    precio: int
    stock: int


@dataclass
class Ticket:
    producto: str
    cantidad: int
    total: int
