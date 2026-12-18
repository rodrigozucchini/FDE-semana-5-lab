"""Los datos que viajan entre las capas (≈ DTOs)."""

from pydantic import BaseModel, Field


class Producto(BaseModel):
    id: int
    nombre: str
    precio: int
    stock: int


class CompraNueva(BaseModel):
    cantidad: int = Field(gt=0)


class Ticket(BaseModel):
    producto: str
    cantidad: int
    total: int
