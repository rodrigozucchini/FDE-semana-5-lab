"""
FASTAPI: VALIDACIONES - Guía simple
===================================

En la carpeta 07 validamos el BODY con esquemas pydantic.
Aquí vemos el resto:

1) Validar la URL: parámetros de ruta (Path) y de query (Query).
2) Validadores REUTILIZABLES con Annotated (≈ decorador custom de class-validator).
3) Cambiar el FORMATO del error (422 -> 400 limpio) (≈ exceptionFactory del ValidationPipe).
4) Validaciones de NEGOCIO: "el email ya existe" (≈ lanzar ConflictException en el service).

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

import re
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Path, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import AfterValidator, BaseModel, BeforeValidator, EmailStr, Field

app = FastAPI(title="Validaciones")


# ===========================================================================
# 1) Validar la URL: Path y Query
# ===========================================================================
# Annotated[tipo, reglas] -> "es de este tipo Y cumple estas reglas".
#
# Nest:
#   @Get(':id') obtener(@Param('id', ParseIntPipe) id: number)
#   + validar a mano que sea > 0
@app.get("/productos/{id}")
def obtener_producto(
    # Path -> parámetro de la RUTA (/productos/5). gt=0 -> mayor que 0
    id: Annotated[int, Path(gt=0, description="ID del producto")],
):
    return {"id": id}


# Nest:
#   @Get() listar(@Query() query: ListarProductosDto)
@app.get("/productos")
def listar_productos(
    # Query -> parámetro después del ? (/productos?buscar=tec&limite=5)
    # Opcional (= None), pero SI viene: entre 2 y 20 letras.
    buscar: Annotated[str | None, Query(min_length=2, max_length=20)] = None,
    # Entre 1 y 100; si no viene, 10.
    limite: Annotated[int, Query(ge=1, le=100)] = 10,
    # Literal -> solo acepta estos valores exactos (≈ @IsIn(['asc','desc']))
    orden: Literal["asc", "desc"] = "asc",
):
    return {"buscar": buscar, "limite": limite, "orden": orden}


# ===========================================================================
# 2) Validadores REUTILIZABLES con Annotated
# ===========================================================================
# En la 07 usamos @field_validator DENTRO de una clase. Pero si la misma
# regla se usa en muchos esquemas, la escribes UNA vez como un "tipo".
#
# Nest: crear un decorador custom con registerDecorator() -> @IsTelefono()

# AfterValidator -> se ejecuta DESPUÉS de comprobar el tipo (ya es str).
def validar_telefono(valor: str) -> str:
    if not re.fullmatch(r"\+?\d{9,15}", valor):
        raise ValueError("teléfono inválido (9 a 15 dígitos, '+' opcional)")
    return valor


def validar_password(valor: str) -> str:
    if not any(c.isdigit() for c in valor):
        raise ValueError("necesita al menos un número")
    if not any(c.isupper() for c in valor):
        raise ValueError("necesita al menos una mayúscula")
    return valor


# BeforeValidator -> se ejecuta ANTES de comprobar el tipo y las reglas.
# Aquí: quita espacios ("  ana  " -> "ana") y DESPUÉS mira min_length.
def quitar_espacios(valor):
    return valor.strip() if isinstance(valor, str) else valor


# Los "tipos" reutilizables: tipo + reglas, con nombre.
Telefono = Annotated[str, AfterValidator(validar_telefono)]
Password = Annotated[str, Field(min_length=8), AfterValidator(validar_password)]
# OJO con el orden en Nombre: Field va ANTES que BeforeValidator.
# Al revés también funciona, pero el mensaje de error sale raro.
Nombre = Annotated[str, Field(min_length=2, max_length=50), BeforeValidator(quitar_espacios)]


# Ahora cualquier esquema los usa como un tipo normal.
class UsuarioCrear(BaseModel):
    nombre: Nombre
    email: EmailStr
    telefono: Telefono
    password: Password


class ContactoCrear(BaseModel):
    nombre: Nombre        # misma regla, sin repetir código
    telefono: Telefono


# ===========================================================================
# 3) Cambiar el FORMATO del error de validación
# ===========================================================================
# Por defecto FastAPI responde 422 con un JSON bastante largo.
# Con un exception_handler lo cambias por lo que quieras.
#
# Nest: new ValidationPipe({ exceptionFactory: (errors) => ... })
#       o un @Catch(BadRequestException) ExceptionFilter
@app.exception_handler(RequestValidationError)
def manejar_validacion(request: Request, exc: RequestValidationError):
    errores = []
    for err in exc.errors():
        # err["loc"] = ("body", "telefono") -> nos quedamos con el campo
        campo = ".".join(str(x) for x in err["loc"][1:])
        # Los ValueError propios llegan como "Value error, mensaje" -> lo limpiamos
        mensaje = err["msg"].removeprefix("Value error, ")
        errores.append({"campo": campo, "mensaje": mensaje})
    return JSONResponse(status_code=400, content={"errores": errores})


# ===========================================================================
# 4) Validaciones de NEGOCIO (las que necesitan la base de datos)
# ===========================================================================
# Pydantic valida FORMATO (¿es un email?), no NEGOCIO (¿ya existe?).
# Eso va en el service.
#
# Excepción propia (≈ class EmailDuplicadoException extends ConflictException)
class ErrorNegocio(Exception):
    def __init__(self, mensaje: str, status_code: int = 409):
        self.mensaje = mensaje
        self.status_code = status_code


# Un solo handler para TODOS los errores de negocio (≈ ExceptionFilter global)
@app.exception_handler(ErrorNegocio)
def manejar_negocio(request: Request, exc: ErrorNegocio):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.mensaje})


emails_registrados = {"ana@x.com"}  # "base de datos"


class UsuariosService:
    def crear(self, usuario: UsuarioCrear) -> dict:
        # Regla de negocio: el email no se puede repetir -> 409 Conflict
        if usuario.email in emails_registrados:
            raise ErrorNegocio("ese email ya está registrado")
        emails_registrados.add(usuario.email)
        return usuario.model_dump(exclude={"password"})


# Orden en que se valida una petición:
#   1. pydantic (formato)    -> si falla: 400 (nuestro handler del punto 3)
#   2. service (negocio)     -> si falla: 409 (handler del punto 4)
#   3. la ruta responde      -> 201
@app.post("/usuarios", status_code=201)
def crear_usuario(usuario: UsuarioCrear, service: UsuariosService = Depends()):
    return service.crear(usuario)


@app.post("/contactos", status_code=201)
def crear_contacto(contacto: ContactoCrear):
    return contacto


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# Annotated[int, Path(gt=0)]                 -> validar /ruta/{id}
# Annotated[str | None, Query(max_length=)]  -> validar ?param=
# Literal["a", "b"]                          -> solo esos valores
# AfterValidator(f)                          -> regla propia (después del tipo)
# BeforeValidator(f)                         -> limpiar antes de validar
# Tipo = Annotated[str, ...]                 -> regla reutilizable
# @app.exception_handler(RequestValidationError) -> cambiar formato del error
# class ErrorNegocio(Exception) + handler    -> errores de negocio (409, 404...)
