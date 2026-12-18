"""
PYDANTIC: ESQUEMAS - Guía simple
================================

¿Qué es un esquema?
-------------------
Un esquema (modelo) es una CLASE que describe cómo tienen que ser los datos:
qué campos hay, de qué tipo, y qué reglas cumplen.

Pydantic hace 3 cosas con él:
1. VALIDA:    si los datos no cumplen, da un error claro.
2. CONVIERTE: "25" (texto) -> 25 (int) si se puede.
3. SERIALIZA: objeto -> dict / JSON.

En Nest: es el DTO + class-validator + class-transformer, todo junto.

Este archivo sirve de dos formas:
  python main.py          -> ejemplos de pydantic solo (sin servidor)
  fastapi dev main.py     -> API usando los esquemas  ->  /docs
"""

from enum import Enum

from fastapi import FastAPI, HTTPException
from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)


# ===========================================================================
# 1) Esquema básico
# ===========================================================================
# Nest:
#   export class ProductoDto {
#     @IsString() nombre: string;
#     @IsNumber() precio: number;
#     @IsBoolean() @IsOptional() activo?: boolean = true;
#   }
class Producto(BaseModel):
    nombre: str              # obligatorio (no tiene valor por defecto)
    precio: float            # obligatorio
    activo: bool = True      # opcional: si no viene, vale True
    descripcion: str | None = None  # opcional: puede ser texto o None


# ===========================================================================
# 2) Reglas con Field (≈ @MinLength, @Min, @Max... de class-validator)
# ===========================================================================
class Rol(str, Enum):        # Enum: solo acepta estos valores (≈ @IsEnum)
    admin = "admin"
    cliente = "cliente"


class UsuarioBase(BaseModel):
    nombre: str = Field(min_length=2, max_length=50)  # largo del texto
    email: EmailStr                                   # tiene que ser email
    edad: int = Field(ge=18, le=120)                  # ge: >=   le: <=
    rol: Rol = Rol.cliente


# ===========================================================================
# 3) Varios esquemas para lo mismo: Crear / Actualizar / Respuesta
# ===========================================================================
# Lo normal es NO usar un solo esquema para todo:
# - al CREAR mandas la contraseña
# - al RESPONDER nunca la devuelves
# - al ACTUALIZAR todo es opcional

# Herencia: UsuarioCrear tiene todo lo de UsuarioBase + password.
# (≈ class CrearUsuarioDto)
class UsuarioCrear(UsuarioBase):
    password: str = Field(min_length=8)

    # Validador de UN campo (≈ un decorador custom de class-validator).
    # Se ejecuta después de validar el tipo.
    @field_validator("password")
    @classmethod
    def password_con_numero(cls, valor: str) -> str:
        if not any(c.isdigit() for c in valor):
            raise ValueError("la contraseña necesita al menos un número")
        return valor  # siempre hay que devolver el valor

    # Otro validador que TRANSFORMA el dato (limpia el nombre).
    @field_validator("nombre")
    @classmethod
    def limpiar_nombre(cls, valor: str) -> str:
        return valor.strip().title()  # "  ana  " -> "Ana"


# Todo opcional para un PATCH (≈ PartialType(CrearUsuarioDto) en Nest).
# En pydantic no hay PartialType: se escribe a mano con "| None = None".
class UsuarioActualizar(BaseModel):
    nombre: str | None = Field(default=None, min_length=2)
    edad: int | None = Field(default=None, ge=18)


# Lo que DEVOLVEMOS: sin password (≈ @Exclude() en la entidad).
class UsuarioRespuesta(UsuarioBase):
    id: int


# ===========================================================================
# 4) Esquemas anidados y listas
# ===========================================================================
class Direccion(BaseModel):
    calle: str
    ciudad: str


class Pedido(BaseModel):
    cliente: str
    direccion: Direccion             # un esquema dentro de otro
    productos: list[Producto]        # lista de esquemas
    etiquetas: list[str] = []        # lista simple

    # Validador de TODO el modelo: para reglas entre varios campos.
    # mode="after" -> se ejecuta cuando ya validó todos los campos.
    @model_validator(mode="after")
    def al_menos_un_producto(self):
        if not self.productos:
            raise ValueError("el pedido necesita al menos un producto")
        return self


# ===========================================================================
# EJEMPLOS SIN SERVIDOR  (python main.py)
# ===========================================================================
def ejemplos():
    print("\n--- 1) Crear y convertir ---")
    # "10.5" es texto, pero pydantic lo convierte a float.
    p = Producto(nombre="Teclado", precio="10.5")
    print(p)                     # nombre='Teclado' precio=10.5 activo=True ...
    print(p.precio + 1)          # 11.5 -> ya es un número

    print("\n--- 2) Error de validación ---")
    try:
        UsuarioBase(nombre="A", email="no-es-email", edad=15)
    except ValidationError as e:
        # e.errors() -> lista con cada error (campo + mensaje)
        for err in e.errors():
            print(f"  {err['loc'][0]}: {err['msg']}")

    print("\n--- 3) Validadores custom ---")
    try:
        UsuarioCrear(nombre="Ana", email="ana@x.com", edad=20, password="sinnumeros")
    except ValidationError as e:
        print(" ", e.errors()[0]["msg"])
    u = UsuarioCrear(nombre="  ana  ", email="ana@x.com", edad=20, password="clave1234")
    print("  nombre limpio:", repr(u.nombre))

    print("\n--- 4) De dict a objeto y de objeto a dict/JSON ---")
    datos = {"nombre": "Ratón", "precio": 5}
    p = Producto.model_validate(datos)     # dict -> objeto (valida)
    print("  model_dump():", p.model_dump())            # objeto -> dict
    print("  model_dump_json():", p.model_dump_json())  # objeto -> texto JSON
    # exclude_unset=True -> solo los campos que se mandaron (útil en PATCH)
    print("  exclude_unset:", p.model_dump(exclude_unset=True))

    print("\n--- 5) Anidados ---")
    pedido = Pedido(
        cliente="Ana",
        direccion={"calle": "Mayor 1", "ciudad": "Madrid"},  # dict -> Direccion
        productos=[{"nombre": "Teclado", "precio": 10}],
    )
    print("  ciudad:", pedido.direccion.ciudad)
    print("  primer producto:", pedido.productos[0].nombre)
    try:
        Pedido(cliente="Ana", direccion={"calle": "x", "ciudad": "y"}, productos=[])
    except ValidationError as e:
        print("  error:", e.errors()[0]["msg"])


# ===========================================================================
# USO EN FASTAPI  (fastapi dev main.py)
# ===========================================================================
app = FastAPI(title="Esquemas Pydantic")

db: dict[int, dict] = {}  # "base de datos" en memoria


# - usuario: UsuarioCrear     -> valida el JSON que llega (si falla: 422)
# - response_model=...        -> filtra lo que SALE (quita password)
@app.post("/usuarios", response_model=UsuarioRespuesta, status_code=201)
def crear_usuario(usuario: UsuarioCrear):
    nuevo_id = len(db) + 1
    db[nuevo_id] = {"id": nuevo_id, **usuario.model_dump()}
    # Devolvemos el dict COMPLETO (con password)...
    # ...pero response_model=UsuarioRespuesta lo quita de la respuesta.
    return db[nuevo_id]


@app.get("/usuarios/{id}", response_model=UsuarioRespuesta)
def obtener_usuario(id: int):
    if id not in db:
        raise HTTPException(404, "No encontrado")
    return db[id]


# PATCH: solo cambia los campos que se mandaron.
@app.patch("/usuarios/{id}", response_model=UsuarioRespuesta)
def actualizar_usuario(id: int, cambios: UsuarioActualizar):
    if id not in db:
        raise HTTPException(404, "No encontrado")
    # exclude_unset=True -> si solo mandas {"edad": 30}, no pisa el nombre
    db[id].update(cambios.model_dump(exclude_unset=True))
    return db[id]


@app.post("/pedidos")
def crear_pedido(pedido: Pedido):
    total = sum(p.precio for p in pedido.productos)
    return {"cliente": pedido.cliente, "total": total}


if __name__ == "__main__":
    ejemplos()


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# class X(BaseModel): campo: tipo          -> esquema
# campo: tipo = valor                      -> opcional con valor por defecto
# campo: tipo | None = None                -> opcional, puede ser None
# Field(min_length=, ge=, le=)             -> reglas
# EmailStr / Enum                          -> email / valores fijos
# @field_validator("campo")                -> validar/transformar un campo
# @model_validator(mode="after")           -> reglas entre varios campos
# X.model_validate(dict)                   -> dict -> objeto
# obj.model_dump() / model_dump_json()     -> objeto -> dict / JSON
# model_dump(exclude_unset=True)           -> solo lo que se mandó (PATCH)
# response_model=X                         -> filtra la respuesta en FastAPI
