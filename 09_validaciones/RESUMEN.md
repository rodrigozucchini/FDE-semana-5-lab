# Resumen: validaciones en FastAPI

## La idea en una frase

En la **07** validamos el **body** con esquemas pydantic. Aquí vemos **todo lo demás**: la URL, las reglas reutilizables, el formato del error y las reglas de negocio.

```
Petición
  │
  ├─ 1. URL (Path, Query)          ─┐
  ├─ 2. Body (esquema pydantic)     ├─ si falla → 400  (handler propio, punto 3)
  │                                ─┘
  ├─ 3. Negocio (service)          → si falla → 409, 404...  (punto 4)
  │
  └─ ✅ La ruta responde
```

---

## 1. Validar la URL: `Path` y `Query`

```python
from typing import Annotated
from fastapi import Path, Query

@app.get("/productos/{id}")
def obtener(id: Annotated[int, Path(gt=0)]): ...
```

`Annotated[tipo, reglas]` se lee: **"es de este tipo Y cumple estas reglas"**.

| Dónde está el dato | Se valida con | Ejemplo URL |
|---|---|---|
| En la ruta `{id}` | `Path(...)` | `/productos/5` |
| Después del `?` | `Query(...)` | `/productos?buscar=tec&limite=5` |
| En un header | `Header(...)` | `token: abc` |

```python
def listar(
    buscar: Annotated[str | None, Query(min_length=2, max_length=20)] = None,
    limite: Annotated[int, Query(ge=1, le=100)] = 10,
    orden: Literal["asc", "desc"] = "asc",
): ...
```

- `= None` → opcional, pero **si viene**, tiene que cumplir las reglas.
- `Literal["asc", "desc"]` → **solo** esos valores (≈ `@IsIn([...])`).

**En Nest:** `@Param('id', ParseIntPipe)` + un DTO para `@Query()`. Aquí va directo en el parámetro.

---

## 2. Validadores reutilizables con `Annotated`

En la 07 usamos `@field_validator` **dentro** de una clase. Si la misma regla aparece en muchos esquemas, se escribe **una vez** como un **tipo con nombre**:

```python
def validar_telefono(valor: str) -> str:
    if not re.fullmatch(r"\+?\d{9,15}", valor):
        raise ValueError("teléfono inválido")
    return valor

Telefono = Annotated[str, AfterValidator(validar_telefono)]
```

Y se usa como cualquier tipo:
```python
class UsuarioCrear(BaseModel):
    telefono: Telefono

class ContactoCrear(BaseModel):
    telefono: Telefono      # misma regla, sin repetir código
```

**En Nest:** sería crear un decorador custom con `registerDecorator()` → `@IsTelefono()`. Aquí es una función y una línea.

### `AfterValidator` vs `BeforeValidator`

| | Cuándo se ejecuta | Para qué |
|---|---|---|
| `AfterValidator(f)` | **después** de comprobar el tipo | reglas extra (el valor ya es `str`, `int`...) |
| `BeforeValidator(f)` | **antes** de comprobar el tipo | **limpiar** o transformar el dato crudo |

```python
Nombre = Annotated[str, Field(min_length=2), BeforeValidator(quitar_espacios)]
# "  a  " → quita espacios → "a" → min_length=2 → ❌ error
```

⚠️ Pon `Field(...)` **antes** que `BeforeValidator`: al revés funciona, pero el mensaje de error sale raro.

### Se pueden combinar varias reglas
```python
Password = Annotated[str, Field(min_length=8), AfterValidator(validar_password)]
```

---

## 3. Cambiar el formato del error

Por defecto FastAPI responde **422** con un JSON largo:
```json
{"detail": [{"type": "greater_than", "loc": ["path", "id"], "msg": "Input should be greater than 0", "input": "0", "ctx": {"gt": 0}}]}
```

Con un `exception_handler` lo dejas como quieras:
```python
@app.exception_handler(RequestValidationError)
def manejar_validacion(request, exc):
    errores = [{"campo": e["loc"][-1], "mensaje": e["msg"]} for e in exc.errors()]
    return JSONResponse(status_code=400, content={"errores": errores})
```

Resultado:
```json
{"errores": [{"campo": "id", "mensaje": "Input should be greater than 0"}]}
```

**En Nest:** `new ValidationPipe({ exceptionFactory })` o un `@Catch()` ExceptionFilter.

> 💡 Se aplica a **toda** la app: errores de URL, body y headers.

---

## 4. Validaciones de negocio

**Pydantic valida el FORMATO, no el NEGOCIO.**

| Pregunta | Quién la responde |
|---|---|
| ¿Es un email válido? | pydantic ✅ |
| ¿Ese email ya está registrado? | **el service** (necesita la base de datos) |
| ¿Hay stock suficiente? | **el service** |
| ¿Este usuario puede editar esto? | **el service** o un `Depends` |

### Excepción propia + un handler para todas

```python
class ErrorNegocio(Exception):
    def __init__(self, mensaje, status_code=409):
        self.mensaje = mensaje
        self.status_code = status_code

@app.exception_handler(ErrorNegocio)
def manejar_negocio(request, exc):
    return JSONResponse(status_code=exc.status_code, content={"error": exc.mensaje})
```

```python
class UsuariosService:
    def crear(self, usuario):
        if usuario.email in emails_registrados:
            raise ErrorNegocio("ese email ya está registrado")   # → 409
```

**En Nest:** `throw new ConflictException('...')` en el service.
(En FastAPI también puedes lanzar `HTTPException(409, ...)` directamente, pero una excepción propia deja el service **sin depender de HTTP**.)

### Códigos de error típicos

| Código | Cuándo |
|---|---|
| **400** | datos con formato inválido (nuestro handler) |
| **401** | no estás autenticado |
| **403** | estás autenticado pero no tienes permiso |
| **404** | no existe |
| **409** | conflicto (ya existe, duplicado) |
| **422** | formato inválido (el **default** de FastAPI) |

---

## Resultados del ejemplo

| Petición | Respuesta |
|---|---|
| `GET /productos/5` | **200** `{"id": 5}` |
| `GET /productos/0` | **400** id debe ser mayor que 0 |
| `GET /productos?limite=500&orden=x` | **400** con los 2 errores juntos |
| `POST /usuarios` (bien) | **201** sin password |
| `POST /usuarios` (mismo email otra vez) | **409** email ya registrado |
| `POST /usuarios` (teléfono `12`) | **400** teléfono inválido |

---

## Chuleta final

```
Annotated[int, Path(gt=0)]                  → validar /ruta/{id}
Annotated[str | None, Query(max_length=)]   → validar ?param=
Literal["a", "b"]                           → solo esos valores
AfterValidator(f)                           → regla propia (después del tipo)
BeforeValidator(f)                          → limpiar antes de validar
Tipo = Annotated[str, ...]                  → regla reutilizable
@app.exception_handler(RequestValidationError) → cambiar formato del error
class ErrorNegocio(Exception) + handler     → errores de negocio (409, 404...)
```
