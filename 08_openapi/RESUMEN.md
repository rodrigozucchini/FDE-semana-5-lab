# Resumen: OpenAPI

## La idea en una frase

**OpenAPI** es un **formato estándar** (un JSON) que **describe tu API**: qué rutas hay, qué reciben, qué devuelven y qué errores pueden dar.

Es como el **manual de instrucciones** de tu API, escrito de forma que lo entienden tanto personas como programas.

---

## OpenAPI vs Swagger (se confunden mucho)

| Nombre | Qué es |
|---|---|
| **OpenAPI** | El **formato** del archivo (`openapi.json`) |
| **Swagger UI** | La **página web** que lee ese archivo y te deja probar las rutas (`/docs`) |
| **ReDoc** | Otra página que lee el mismo archivo, solo para leer (`/redoc`) |

Antes todo se llamaba "Swagger"; desde la versión 3 el formato se llama **OpenAPI**.

---

## Las 3 URLs automáticas de FastAPI

| URL | Qué ves |
|---|---|
| `/docs` | **Swagger UI**: documentación + botón "Try it out" para probar |
| `/redoc` | **ReDoc**: documentación más limpia, solo lectura |
| `/openapi.json` | El **JSON crudo** con la descripción de la API |

```bash
fastapi dev main.py
# → http://127.0.0.1:8000/docs
```

---

## ¿De dónde saca FastAPI la información?

**Todo sale de tu código, sin escribir nada extra:**

| Tu código | Lo que aparece en OpenAPI |
|---|---|
| `@app.post("/productos")` | la ruta y su método |
| `producto: ProductoCrear` | el JSON que recibe |
| `response_model=Producto` | el JSON que devuelve |
| `Field(min_length=2, gt=0)` | las reglas de cada campo |
| `id: int` en la ruta | parámetros de la URL |
| validación de pydantic | el error **422** |

Lo que añades tú son solo **parámetros para que quede más claro** (descripciones, ejemplos, grupos).

---

## FastAPI vs Nest

En Nest hay que instalar `@nestjs/swagger` y llenar el código de decoradores. En FastAPI casi todo sale solo.

| Qué | Nest (`@nestjs/swagger`) | FastAPI |
|---|---|---|
| Activar | `SwaggerModule.setup('docs', app, doc)` | **viene activado** |
| Info general | `new DocumentBuilder().setTitle(...)` | `FastAPI(title=, description=, version=)` |
| Grupo de rutas | `@ApiTags('Productos')` | `tags=["Productos"]` |
| Título de la ruta | `@ApiOperation({ summary })` | `summary="..."` |
| Descripción larga | `@ApiOperation({ description })` | el **docstring** de la función |
| Campo del DTO | `@ApiProperty({ description, example })` | `Field(description=, examples=[...])` |
| Tipos de los campos | hay que repetirlos en `@ApiProperty` | **salen solos** de los tipos |
| Otras respuestas | `@ApiNotFoundResponse({ type: Error })` | `responses={404: {"model": Error}}` |
| Ruta obsoleta | `@ApiOperation({ deprecated: true })` | `deprecated=True` |
| Ocultar ruta | `@ApiExcludeEndpoint()` | `include_in_schema=False` |

---

## Cómo mejorar la documentación (lo que hay en `main.py`)

### 1. Info general
```python
app = FastAPI(
    title="Tienda API",
    description="Texto en **Markdown**",
    version="1.0.0",
    openapi_tags=[{"name": "Productos", "description": "Todo sobre productos"}],
)
```

### 2. Campos con descripción y ejemplo
```python
class ProductoCrear(BaseModel):
    nombre: str = Field(description="Nombre del producto", examples=["Teclado"])
```
El ejemplo es lo que aparece **ya escrito** al pulsar "Try it out".

### 3. Documentar una ruta
```python
@app.post(
    "/productos",
    tags=["Productos"],          # grupo
    summary="Crear un producto", # título
    response_model=Producto,     # qué devuelve
    status_code=201,
)
def crear_producto(producto: ProductoCrear):
    """Descripción larga en **Markdown**."""   # ← docstring
```

### 4. Documentar errores
Por defecto `/docs` solo muestra **200** y **422**. Si tu ruta puede dar **404**, hay que decirlo:
```python
@app.get("/productos/{id}", responses={404: {"model": Error}})
```

### 5. Obsoletas y ocultas
```python
@app.get("/viejo", deprecated=True)         # aparece tachada
@app.get("/health", include_in_schema=False) # no aparece
```

---

## ¿Para qué sirve el `openapi.json`?

```bash
python main.py     # genera openapi.json en esta carpeta
```

| Uso | Herramienta |
|---|---|
| **Generar el cliente del frontend** en TypeScript | `openapi-typescript`, `orval`, `openapi-generator` |
| **Importar en Postman / Insomnia** | Import → `openapi.json` |
| **Compartir** con otro equipo | mandarles el archivo o la URL |
| **Tests de contrato** | `schemathesis` |

El más útil: **generar el cliente del frontend**. Si cambias la API, regeneras el archivo y el frontend se actualiza con los tipos correctos.

---

## Chuleta final

```
/docs  /redoc  /openapi.json            → URLs automáticas
FastAPI(title=, description=, version=) → info general
openapi_tags=[{"name":, "description":}] → describir grupos
Field(description=, examples=[...])     → documentar campos
tags= / summary= / docstring            → documentar ruta
response_model= / status_code=          → qué devuelve
responses={404: {"model": Error}}       → otros códigos
deprecated=True                         → marcar obsoleta
include_in_schema=False                 → ocultar de /docs
app.openapi()                           → el JSON como dict de Python
```
