# Resumen: Depends (≈ providers de Nest)

## La idea en una frase

`Depends` le dice a FastAPI: **"antes de ejecutar esta ruta, ejecuta ESTO y pásame el resultado"**.

Es la **inyección de dependencias** de FastAPI, el equivalente a los **providers** de Nest.

```ts
// Nest
constructor(private service: UsuariosService) {}
```
```python
# FastAPI
def ruta(service: UsuariosService = Depends()):
```

---

## Nest vs FastAPI

| Nest | FastAPI |
|---|---|
| `@Injectable()` | nada, cualquier clase o función sirve |
| registrar en `providers: [...]` del módulo | nada, no hay módulos |
| inyectar en el `constructor` | `= Depends()` en el parámetro de la ruta |
| singleton por defecto | **uno nuevo por petición** por defecto |
| Guards (`@UseGuards`) | una dependencia que lanza `HTTPException` |
| `overrideProvider()` en tests | `app.dependency_overrides` |

**Mi opinión:** es más simple que Nest. Menos magia, menos archivos, y no hay que registrar nada.

---

## Los 6 usos (los mismos que en `main.py`)

### 1. Función con parámetros comunes
Para no repetir los mismos parámetros en muchas rutas.

```python
def paginacion(pagina: int = 1, limite: int = 10):
    return {"pagina": pagina, "limite": limite}

@app.get("/articulos")
def listar(pag: dict = Depends(paginacion)): ...
```
`GET /articulos?pagina=2` → `pag = {"pagina": 2, "limite": 10}`

### 2. Service con una clase (≈ `@Injectable`)

```python
class UsuariosService:
    def listar(self): return ["Ana", "Luis"]

@app.get("/usuarios")
def listar(service: UsuariosService = Depends()): ...
```

- `Depends()` vacío → FastAPI mira el **tipo** y hace `UsuariosService()` por ti.
- ⚠️ Se crea **uno nuevo en cada petición** (como `Scope.REQUEST` en Nest).

### 3. Singleton (≈ el default de Nest)
Si quieres **una sola instancia** compartida, la creas una vez y la devuelves con una función:

```python
contador = ContadorService()       # se crea 1 vez al arrancar

def get_contador():
    return contador                # siempre la misma

@app.get("/visitas")
def visitas(c: ContadorService = Depends(get_contador)): ...
```

### 4. Dependencias anidadas (service que usa otro service)

```ts
// Nest
@Injectable() class ProductosService {
  constructor(private repo: ProductosRepo) {}
}
```
```python
# FastAPI
class ProductosService:
    def __init__(self, repo: ProductosRepo = Depends()):
        self.repo = repo
```
FastAPI crea primero `ProductosRepo`, luego `ProductosService`, todo solo.

### 5. Autenticación (≈ Guard)
Si la dependencia lanza un error, **la ruta nunca se ejecuta**.

```python
def verificar_token(token: str = Header()):
    if token != "secreto":
        raise HTTPException(401, "Token inválido")
    return "ana"

@app.get("/perfil")
def perfil(usuario: str = Depends(verificar_token)): ...
```

**Proteger un router entero** (≈ `@UseGuards` en el controller):
```python
router = APIRouter(prefix="/admin", dependencies=[Depends(verificar_token)])
```

| Petición | Respuesta |
|---|---|
| sin header `token` | **422** (falta un dato obligatorio) |
| `token: malo` | **401** Token inválido |
| `token: secreto` | ✅ entra |

### 6. Con `yield`: abrir y cerrar (base de datos)

```python
def get_db():
    db = abrir_conexion()     # ANTES de la ruta
    try:
        yield db              # se lo paso a la ruta
    finally:
        db.close()            # DESPUÉS de la ruta (aunque falle)
```
Orden: **abro → se ejecuta la ruta → cierro**.

---

## Extra: forma moderna con `Annotated`

La documentación de FastAPI ahora recomienda escribirlo así. Hace lo mismo, pero permite **reutilizar** el tipo:

```python
from typing import Annotated

UsuarioActual = Annotated[str, Depends(verificar_token)]

@app.get("/perfil")
def perfil(usuario: UsuarioActual): ...

@app.get("/pedidos")
def pedidos(usuario: UsuarioActual): ...   # sin repetir Depends
```

---

## Extra: tests (≈ `overrideProvider` de Nest)
Puedes reemplazar una dependencia por una falsa:

```python
class ServiceFalso:
    def listar(self): return ["fake"]

app.dependency_overrides[UsuariosService] = ServiceFalso
# ahora GET /usuarios devuelve ["fake"]
```

---

## Chuleta final

```
x = Depends(funcion)                   → ejecuta la función y te da el resultado
x: Clase = Depends()                   → crea Clase() (uno por petición)
Depends(get_singleton)                 → siempre la misma instancia
__init__(self, y: Y = Depends())       → dependencias anidadas
raise HTTPException(401) en la dep.    → Guard
APIRouter(dependencies=[Depends(f)])   → aplicar a todo un router
yield en la dependencia                → abrir antes / cerrar después
app.dependency_overrides[X] = Falso    → mockear en tests
```
