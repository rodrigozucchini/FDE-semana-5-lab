from fastapi import APIRouter

from . import servicio
from .repositorio import Producto

router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("/{id}")
def obtener(id: int) -> Producto:
    return servicio.obtener(id)
