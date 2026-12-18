# Resumen: manejo de errores

## Dos partes

| Parte | Qué ves | Cómo se ejecuta |
|---|---|---|
| **A) Python puro** | `try` / `except` / `else` / `finally` / `raise` | `python main.py` |
| **B) FastAPI** | convertir cada error en una respuesta HTTP con **el mismo formato** | `fastapi dev main.py` |

---

# A) Errores en Python

## `try` / `except` (≈ `try` / `catch`)

```ts
// JS / TS
try { ... } catch (e) { ... } finally { ... }
```
```python
# Python
try:
    resultado = 10 / 0
except ZeroDivisionError as e:   # 'as e' guarda el error
    print(e)
finally:
    print("siempre")
```

## Varios `except`, uno por tipo de error

En JS hay **un solo** `catch` y dentro preguntas con `instanceof`. En Python pones **un `except` por tipo**:

```python
try:
    numero = int(valor)
except ValueError:      # "abc" → no es número
    ...
except TypeError:       # None → tipo incorrecto
    ...
```

Se revisan **en orden, de arriba a abajo**: pon los **más concretos primero** y `except Exception` al final.

## `else` → solo si NO hubo error (no existe en JS)

```python
try:
    numero = int("42")
except ValueError:
    print("falló")
else:
    print("todo bien")      # solo si el try no falló
finally:
    print("siempre")        # pase lo que pase
```

| Bloque | Cuándo se ejecuta |
|---|---|
| `try` | siempre, primero |
| `except` | solo si hubo error **de ese tipo** |
| `else` | solo si **no** hubo error |
| `finally` | **siempre** (cerrar archivos, conexiones...) |

## `raise` (≈ `throw`)

```python
if cantidad > saldo:
    raise ValueError("saldo insuficiente")
```

## Errores propios (≈ `class MiError extends Error`)

```python
class SaldoInsuficiente(Exception):
    pass

raise SaldoInsuficiente("no te alcanza")
```

## `raise ... from e` → relanzar guardando la causa

```python
try:
    int(os.environ["PUERTO"])
except ValueError as e:
    raise ConfigError("PUERTO mal configurado") from e
```
El error nuevo **recuerda** el original (`e.__cause__`), lo que ayuda a depurar. ≈ `new Error('...', { cause: e })` en JS.

## Errores comunes de Python

| Error | Cuándo pasa |
|---|---|
| `ValueError` | valor incorrecto: `int("abc")` |
| `TypeError` | tipo incorrecto: `int(None)`, `"a" + 1` |
| `KeyError` | clave que no existe en un dict: `d["x"]` |
| `IndexError` | posición que no existe en una lista: `lista[99]` |
| `AttributeError` | atributo que no existe: `None.nombre` |
| `ZeroDivisionError` | dividir entre 0 |
| `FileNotFoundError` | archivo que no existe |

---

# B) Errores en FastAPI

## El objetivo: **un solo formato** para todos los errores

Así el frontend **siempre sabe qué esperar**, falle lo que falle:

```json
{
  "error": {
    "codigo": "NO_ENCONTRADO",
    "mensaje": "no existe el usuario 9",
    "ruta": "/usuarios/9"
  }
}
```

## Los 4 handlers

```
Error lanzado
   │
   ├─ ¿Es un AppError (propio)?         → handler 1 → 404, 409, 403...
   ├─ ¿Es un HTTPException?             → handler 2 → su status
   ├─ ¿Falló la validación (pydantic)?  → handler 3 → 422 + detalles
   └─ ¿Cualquier otra cosa (un bug)?    → handler 4 → 500 genérico + log
```

| Handler | Captura | En Nest |
|---|---|---|
| `@app.exception_handler(AppError)` | tus errores propios | `@Catch(HttpException)` |
| `@app.exception_handler(StarletteHTTPException)` | `HTTPException` + 404/405 automáticos | `@Catch(HttpException)` |
| `@app.exception_handler(RequestValidationError)` | errores de pydantic | `ValidationPipe({ exceptionFactory })` |
| `@app.exception_handler(Exception)` | **todo lo demás** (bugs) | `@Catch()` sin argumentos |

### 1. Jerarquía de errores propios

```python
class AppError(Exception):       # la BASE
    status = 400
    codigo = "ERROR"
    def __init__(self, mensaje):
        self.mensaje = mensaje

class NoEncontrado(AppError):    # ≈ NotFoundException
    status = 404
    codigo = "NO_ENCONTRADO"

class Conflicto(AppError):       # ≈ ConflictException
    status = 409
    codigo = "CONFLICTO"
```

**Un solo handler** para la clase base captura **todas las hijas**:
```python
@app.exception_handler(AppError)
def manejar(request, exc):
    return JSONResponse(exc.status, {"error": {"codigo": exc.codigo, ...}})
```

Y en el código solo haces:
```python
raise NoEncontrado("no existe el usuario 9")    # → 404
```

Para un error nuevo, creas una clase de 3 líneas; **no hace falta otro handler**.

### 2. `HTTPException`: el de Starlette, no el de FastAPI

```python
from starlette.exceptions import HTTPException as StarletteHTTPException

@app.exception_handler(StarletteHTTPException)
```

¿Por qué el de Starlette? Porque FastAPI lanza ese **por su cuenta** cuando una ruta no existe (**404**) o el método no es válido (**405**). Si capturas el de FastAPI, esos se te escapan con el formato viejo.

### 3. Validación
Igual que en la 09, pero con el formato común y los errores en `detalles`.

### 4. Errores inesperados → 500 sin filtrar información

```python
@app.exception_handler(Exception)
def manejar_inesperado(request, exc):
    logger.error("Error inesperado", exc_info=exc)   # el detalle → al LOG
    return JSONResponse(500, {"error": {"mensaje": "algo salió mal"}})  # al cliente → genérico
```

⚠️ **Nunca** mandes el error real al cliente: puede tener rutas de archivos, SQL o datos internos.

| Quién | Qué ve |
|---|---|
| Cliente | `"algo salió mal"` |
| Tú, en el log | el error completo con **archivo y línea**: `main.py, line 222: IndexError` |

---

## Resultados del ejemplo

| Petición | Status | `codigo` |
|---|---|---|
| `GET /usuarios/1` | 200 | — |
| `GET /usuarios/9` | 404 | `NO_ENCONTRADO` |
| `POST /usuarios?nombre=Ana` | 409 | `CONFLICTO` |
| `DELETE /usuarios/1` | 403 | `SIN_PERMISO` |
| `GET /rapido` | 418 | `HTTP_ERROR` |
| `GET /no-existe` | 404 | `HTTP_ERROR` (automático de FastAPI) |
| `GET /usuarios/abc` | 422 | `VALIDACION` |
| `GET /bug` | 500 | `ERROR_INTERNO` |

---

## ¿`HTTPException` o error propio?

| | `HTTPException` | Error propio (`NoEncontrado`) |
|---|---|---|
| Rapidez | ✅ una línea | hay que crear la clase |
| Dónde usarlo | en la **ruta** | en el **service** |
| El service depende de HTTP | ❌ sí | ✅ no |
| Formato y código uniformes | hay que repetirlos | ✅ salen solos |

**Mi recomendación:** `HTTPException` para casos rápidos en la ruta, y errores propios para todo lo que pase en el service.

---

## Chuleta final

```
Python:
  try / except Tipo as e / else / finally
  raise ValueError("msg")               → lanzar (≈ throw)
  class MiError(Exception): pass        → error propio
  raise Nuevo("msg") from e             → relanzar guardando la causa

FastAPI:
  class AppError(Exception) + hijas     → jerarquía de errores propios
  @app.exception_handler(AppError)      → un handler para todas las hijas
  @app.exception_handler(StarletteHTTPException) → HTTPException + 404/405 automáticos
  @app.exception_handler(RequestValidationError) → errores de pydantic
  @app.exception_handler(Exception)     → bugs → 500 genérico + log
```
