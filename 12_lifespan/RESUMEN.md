# Resumen: lifespan

## La idea en una frase

El **lifespan** es código que se ejecuta **una vez al arrancar** la app y **una vez al apagarla**.

Piénsalo como una **tienda**: abres la persiana y enciendes las luces, atiendes clientes todo el día, y al final apagas y cierras.

```
fastapi dev main.py
   │
   ├─ ARRANQUE   (antes del yield)     → conectar la DB
   ├─ yield                            → atiende peticiones
   └─ APAGADO    (después del yield)   → cerrar la DB
Ctrl+C
```

---

## La forma básica

```python
@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.db = await conectar()      # ARRANQUE
    try:
        yield                            # la app funciona
    finally:
        await app.state.db.cerrar()      # APAGADO

app = FastAPI(lifespan=lifespan)         # ⚠️ sin esto no se ejecuta
```

| Pieza | Qué hace |
|---|---|
| `@asynccontextmanager` | convierte la función en algo con entrada y salida |
| antes del `yield` | arranque; la app no atiende hasta que termine |
| `yield` | la app está viva |
| `finally` | apagado |
| `app.state` | guarda cosas para toda la app |

Si el arranque falla, **la app no arranca**. Es bueno: te enteras enseguida de que la DB no conecta.

---

## Nest vs FastAPI

| Nest | FastAPI |
|---|---|
| `onModuleInit()` | antes del `yield` |
| `onApplicationShutdown()` | después del `yield` |
| `app.enableShutdownHooks()` | no hace falta |
| provider singleton | `app.state` + `Depends` |

---

## Usar el recurso en una ruta

```python
def get_db(request: Request):
    return request.app.state.db

@app.get("/usuarios")
async def listar(db: BaseDatos = Depends(get_db)): ...
```

---

## No confundir

| | Cuándo se ejecuta | Ejemplo |
|---|---|---|
| **lifespan** (12) | 1 vez por **app** | abrir el pool de conexiones |
| **middleware** (11) | en **cada petición** | medir el tiempo |
| **`Depends` con `yield`** (06) | en cada petición **de las rutas que lo piden** | una sesión de la DB |

| | Cuánto dura |
|---|---|
| `app.state` | toda la vida de la app |
| `request.state` | una sola petición |

Lo típico es combinarlos: el **lifespan** abre el pool y **`Depends`** saca una conexión para cada petición.

---

## Cuidado con

- **`@app.on_event("startup")`**: es la forma vieja. La verás en tutoriales; usa `lifespan`.
- **Varios workers** (`fastapi run --workers 4`): cada uno es un proceso (carpeta 03), así que el lifespan se ejecuta **4 veces** y `app.state` no se comparte entre ellos.
- **Cierre forzado** (`kill -9`): el apagado **no** se ejecuta.
- **Tests**: el lifespan solo corre si usas `with`:

```python
with TestClient(app) as client:
    client.get("/usuarios")
```

---

## Chuleta final

```
@asynccontextmanager + yield   → definir el lifespan
FastAPI(lifespan=lifespan)     → conectarlo a la app
app.state.x = valor            → guardar para toda la app
request.app.state.x            → leerlo en una ruta o Depends
with TestClient(app) as c      → ejecutarlo en los tests
```
