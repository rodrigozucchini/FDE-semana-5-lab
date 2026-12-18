"""
DISEÑO DE APIS: VERSIONADO - Guía simple
========================================

¿Qué problema resuelve?
-----------------------
Tu API ya la usa gente (una app móvil, otro equipo...). Si cambias el
formato de una respuesta, se les ROMPE.

Con versiones, la vieja sigue igual y los cambios van en una nueva:
    /v1/usuarios  -> formato viejo (no se toca)
    /v2/usuarios  -> formato nuevo

En Nest: app.enableVersioning({ type: VersioningType.URI })
         + @Controller({ path: 'usuarios', version: '1' })

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Response
from pydantic import BaseModel

app = FastAPI(title="Versionado")


# ===========================================================================
# 1) Los datos y la lógica: UNA sola vez, compartidos por las dos versiones
# ===========================================================================
# Lo que cambia entre versiones es el FORMATO, no la lógica.
usuarios = {
    1: {"id": 1, "nombre": "Ana", "apellido": "García"},
    2: {"id": 2, "nombre": "Luis", "apellido": "Pérez"},
}


def buscar_usuario(id: int) -> dict:
    if id not in usuarios:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return usuarios[id]


# ===========================================================================
# 2) Avisar de que la v1 se va a apagar
# ===========================================================================
# Son headers estándar. La v1 sigue funcionando, pero el cliente ve el aviso.
def avisar_v1_obsoleta(response: Response):
    # Desde cuándo está obsoleta (fecha en segundos, con @ delante)
    response.headers["Deprecation"] = "@1767225600"  # 1 de enero de 2026
    # Cuándo se apaga del todo
    response.headers["Sunset"] = "Thu, 31 Dec 2026 23:59:59 GMT"


# ===========================================================================
# 3) VERSIÓN 1: el nombre completo va en un solo campo
# ===========================================================================
class UsuarioV1(BaseModel):
    id: int
    nombre: str  # "Ana García"


router_v1 = APIRouter(
    prefix="/v1",
    tags=["v1"],
    deprecated=True,                            # sale tachada en /docs
    dependencies=[Depends(avisar_v1_obsoleta)],  # en todas las rutas v1
)


@router_v1.get("/usuarios/{id}")
def obtener_usuario_v1(id: int) -> UsuarioV1:
    u = buscar_usuario(id)
    return UsuarioV1(id=u["id"], nombre=f"{u['nombre']} {u['apellido']}")


# ===========================================================================
# 4) VERSIÓN 2: nombre y apellido separados
# ===========================================================================
# 'nombre' ahora significa otra cosa: eso ROMPE a los clientes de la v1,
# y por eso hace falta una versión nueva.
class UsuarioV2(BaseModel):
    id: int
    nombre: str    # "Ana"
    apellido: str  # "García"


router_v2 = APIRouter(prefix="/v2", tags=["v2"])


@router_v2.get("/usuarios/{id}")
def obtener_usuario_v2(id: int) -> UsuarioV2:
    return UsuarioV2(**buscar_usuario(id))


app.include_router(router_v1)
app.include_router(router_v2)


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# APIRouter(prefix="/v1")      -> un router por versión
# lógica compartida            -> solo cambian los esquemas
# deprecated=True              -> tachada en /docs
# headers Deprecation / Sunset -> avisar al cliente
