# Resumen: FastAPI Routers

## La idea en una frase

Un **router** (`APIRouter`) es un **grupo de rutas** del mismo tema. Sirve para **ordenar** tu API en vez de tener todo en un solo archivo gigante.

Piénsalo como un **edificio**: la `app` es el edificio y cada router es un **piso** (usuarios, productos, pedidos...).

---

## Instalar y ejecutar

```bash
pip install "fastapi[standard]"
fastapi dev main.py
```

Abre **http://127.0.0.1:8000/docs**: FastAPI genera una página donde puedes **probar todas las rutas** con botones.

---

## Las 3 piezas

| Pieza | Qué hace |
|---|---|
| `APIRouter(prefix="/usuarios", tags=["Usuarios"])` | Crea el grupo de rutas |
| `@router.get("/")`, `@router.post("/")` | Define rutas **dentro** del grupo |
| `app.include_router(router)` | **Enchufa** el grupo a la app |

### `prefix` → el comienzo de todas las rutas

```python
router = APIRouter(prefix="/usuarios")

@router.get("/")       # → GET /usuarios
@router.get("/{id}")   # → GET /usuarios/1
```

No tienes que repetir `/usuarios` en cada ruta.

### `tags` → agrupa en `/docs`
Solo sirve para que en la documentación aparezcan las rutas agrupadas bajo "Usuarios", "Productos", etc.

### `include_router` → enchufar
⚠️ Si te olvidas de esta línea, las rutas del router **no existen** (da 404).

```python
app = FastAPI()
app.include_router(router_usuarios)
app.include_router(router_productos)
```

---

## Sin router vs con router

**Sin router** (todo en `app`):
```python
@app.get("/usuarios")
@app.get("/usuarios/{id}")
@app.get("/productos")
@app.get("/productos/{id}")
# ... 50 rutas más en el mismo archivo 😵
```

**Con router**: cada tema en su grupo, y la app solo los junta.

---

## Cómo se ve en un proyecto real (varios archivos)

En `main.py` está todo junto para aprender. En la práctica, **cada router va en su propio archivo**:

```
mi_api/
├── main.py
└── routers/
    ├── __init__.py      ← archivo vacío (hace que 'routers' sea un paquete)
    ├── usuarios.py
    └── productos.py
```

**`routers/usuarios.py`**
```python
from fastapi import APIRouter

router = APIRouter(prefix="/usuarios", tags=["Usuarios"])

@router.get("/")
def listar_usuarios():
    return {"1": "Ana"}
```

**`routers/productos.py`**
```python
from fastapi import APIRouter

router = APIRouter(prefix="/productos", tags=["Productos"])

@router.get("/")
def listar_productos():
    return {"1": "Teclado"}
```

**`main.py`**
```python
from fastapi import FastAPI
from routers import usuarios, productos

app = FastAPI()
app.include_router(usuarios.router)
app.include_router(productos.router)
```

---

## Extras que aparecen en el ejemplo

| Cosa | Qué hace |
|---|---|
| `{id}` en la ruta | Parámetro de la URL: `/usuarios/1` → `id = 1` |
| `id: int` | FastAPI lo convierte a número solo (y da error si no lo es) |
| `nombre: str` (sin `{}` en la ruta) | Parámetro de query: `/usuarios?nombre=Marta` |
| `raise HTTPException(404, ...)` | Devuelve un error HTTP (404 = no encontrado) |
| `return {...}` | FastAPI lo convierte a JSON solo |

---

## Rutas del ejemplo

```
GET  /                 → inicio
GET  /usuarios         → lista usuarios
GET  /usuarios/{id}    → un usuario (404 si no existe)
POST /usuarios         → crea usuario (?nombre=...)
GET  /productos        → lista productos
GET  /productos/{id}   → un producto
```

---

## Chuleta final

```
router = APIRouter(prefix="/x", tags=["X"])  → crea un grupo de rutas
@router.get("/") / @router.post("/")         → rutas del grupo
app.include_router(router)                   → lo enchufa a la app
fastapi dev main.py                          → arranca el servidor
http://127.0.0.1:8000/docs                   → probar las rutas
```
