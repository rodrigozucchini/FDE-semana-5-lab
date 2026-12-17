# Router de usuarios (≈ UsuariosController + UsuariosModule en Nest)
from fastapi import APIRouter
from pydantic import BaseModel, EmailStr

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])


# Modelo de entrada (≈ CrearUsuarioDto)
class CrearUsuario(BaseModel):
    nombre: str
    email: EmailStr


@router.get("/")
def listar_usuarios():
    return [{"id": 1, "nombre": "Ana"}]


@router.post("/")
def crear_usuario(usuario: CrearUsuario):
    return {"creado": usuario}
