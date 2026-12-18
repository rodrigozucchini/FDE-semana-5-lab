"""
FASTAPI: OPENAPI - Guía simple
==============================

¿Qué es OpenAPI?
----------------
Un FORMATO ESTÁNDAR (un JSON) que describe tu API:
qué rutas hay, qué reciben, qué devuelven y qué errores pueden dar.

FastAPI lo GENERA SOLO a partir de tus rutas y esquemas pydantic.
Con él se construyen dos páginas de documentación:
  /docs          -> Swagger UI (puedes probar las rutas)
  /redoc         -> ReDoc (solo lectura, más bonita para leer)
  /openapi.json  -> el JSON crudo

En Nest: hay que instalar @nestjs/swagger y poner @ApiProperty(),
@ApiTags(), @ApiResponse()... Aquí casi todo sale solo, y lo que
quieras añadir son parámetros normales.

Ejecutar:  fastapi dev main.py      -> http://127.0.0.1:8000/docs
Exportar:  python main.py           -> guarda openapi.json en esta carpeta
"""

import json

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

# ===========================================================================
# 1) Información general de la API
# ===========================================================================
# Nest:
#   new DocumentBuilder().setTitle('...').setDescription('...').setVersion('1.0')
#
# Todo esto aparece arriba del todo en /docs.
# 'description' acepta Markdown (negritas, listas, enlaces...).
app = FastAPI(
    title="Tienda API",
    description="""
API de ejemplo para aprender **OpenAPI**.

* **Productos**: crear y consultar productos.
* **Interno**: rutas ocultas en la documentación.
""",
    version="1.0.0",
    contact={"name": "Soporte", "email": "soporte@ejemplo.com"},
    # Descripción de cada grupo (tag) que se ve en /docs
    openapi_tags=[
        {"name": "Productos", "description": "Todo sobre productos"},
    ],
    # Cambiar las URLs de la documentación (opcional):
    # docs_url="/swagger", redoc_url=None, openapi_url="/api.json"
)


# ===========================================================================
# 2) Esquemas con descripción y ejemplos (≈ @ApiProperty de Nest)
# ===========================================================================
# Nest:
#   @ApiProperty({ description: 'Nombre del producto', example: 'Teclado' })
#   nombre: string;
class ProductoCrear(BaseModel):
    nombre: str = Field(
        min_length=2,
        description="Nombre del producto",  # aparece debajo del campo
        examples=["Teclado mecánico"],       # valor de ejemplo en /docs
    )
    precio: float = Field(gt=0, description="Precio en euros", examples=[49.99])


class Producto(ProductoCrear):
    id: int = Field(examples=[1])


# Esquema para documentar los errores
class Error(BaseModel):
    detail: str = Field(examples=["Producto no encontrado"])


db: dict[int, Producto] = {}


# ===========================================================================
# 3) Documentar cada ruta (≈ @ApiTags, @ApiOperation, @ApiResponse)
# ===========================================================================
@app.post(
    "/productos",
    tags=["Productos"],                      # grupo en /docs (≈ @ApiTags)
    summary="Crear un producto",             # título corto (≈ @ApiOperation)
    response_model=Producto,                 # qué devuelve (esquema)
    status_code=201,                         # código de éxito
    response_description="El producto creado",
)
def crear_producto(producto: ProductoCrear):
    # El DOCSTRING (este texto entre comillas triples) se usa como
    # descripción larga de la ruta en /docs. Acepta Markdown.
    """
    Crea un producto nuevo.

    - **nombre**: mínimo 2 letras
    - **precio**: mayor que 0
    """
    nuevo = Producto(id=len(db) + 1, **producto.model_dump())
    db[nuevo.id] = nuevo
    return nuevo


@app.get(
    "/productos/{id}",
    tags=["Productos"],
    summary="Obtener un producto",
    response_model=Producto,
    # Documentar otros códigos de respuesta (≈ @ApiNotFoundResponse)
    # Sin esto, /docs solo muestra el 200 y el 422.
    responses={404: {"model": Error, "description": "No existe ese producto"}},
)
def obtener_producto(id: int):
    """Busca un producto por su **id**."""
    if id not in db:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return db[id]


# ===========================================================================
# 4) Rutas obsoletas y ocultas
# ===========================================================================
# deprecated=True -> aparece tachada en /docs (sigue funcionando)
@app.get("/productos-viejo", tags=["Productos"], deprecated=True)
def productos_viejo():
    """Usa **GET /productos/{id}** en su lugar."""
    return list(db.values())


# include_in_schema=False -> NO aparece en la documentación (≈ @ApiExcludeEndpoint)
# Útil para rutas internas: health checks, métricas...
@app.get("/health", include_in_schema=False)
def health():
    return {"ok": True}


# ===========================================================================
# 5) Exportar el openapi.json a un archivo
# ===========================================================================
# app.openapi() devuelve el esquema OpenAPI como un dict de Python.
# Guardarlo sirve para: generar clientes (frontend), compartirlo,
# importarlo en Postman/Insomnia...
if __name__ == "__main__":
    with open("openapi.json", "w", encoding="utf-8") as f:
        json.dump(app.openapi(), f, indent=2, ensure_ascii=False)
    print("Guardado openapi.json")


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# FastAPI(title=, description=, version=)  -> info general
# openapi_tags=[{"name":, "description":}] -> describir grupos
# Field(description=, examples=[...])      -> documentar campos
# tags= / summary= / docstring             -> documentar ruta
# response_model= / status_code=           -> qué devuelve
# responses={404: {"model": Error}}        -> otros códigos
# deprecated=True                          -> marcar obsoleta
# include_in_schema=False                  -> ocultar de /docs
# app.openapi()                            -> el JSON como dict
# /docs  /redoc  /openapi.json             -> URLs automáticas
