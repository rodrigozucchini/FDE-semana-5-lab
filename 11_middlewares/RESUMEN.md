# Resumen: middlewares

## La idea en una frase

Un **middleware** es código que se ejecuta en **todas las peticiones**, **antes** y **después** de la ruta.

```
petición → [middleware: ANTES] → ruta → [middleware: DESPUÉS] → respuesta
```

Piénsalo como el **control de seguridad de un aeropuerto**: todos los pasajeros pasan por ahí, vayan al vuelo que vayan.

**Sirve para cosas de TODAS las rutas:** medir tiempos, logs, headers, CORS, comprimir, bloquear...

---

## La forma básica

```python
@app.middleware("http")
async def medir_tiempo(request: Request, call_next):
    inicio = time.perf_counter()            # ── ANTES de la ruta

    response = await call_next(request)     # ── se ejecuta la ruta

    duracion = time.perf_counter() - inicio # ── DESPUÉS de la ruta
    response.headers["X-Tiempo"] = f"{duracion * 1000:.1f}ms"
    return response
```

| Pieza | Qué es |
|---|---|
| `request` | la petición que llega |
| `call_next(request)` | "sigue adelante": ejecuta lo que queda (otros middlewares + la ruta) y devuelve la respuesta |
| `response` | la respuesta, que **todavía puedes modificar** antes de devolverla |

⚠️ Es `async def` y lleva `await call_next(...)` (lo vimos en la carpeta **01**).

---

## Nest vs FastAPI

En Nest hay **varias piezas** para cosas parecidas. En FastAPI, el middleware cubre varias:

| Nest | Qué hace | FastAPI |
|---|---|---|
| **Middleware** | código **antes** de la ruta (`next()`) | middleware (parte de antes) |
| **Interceptor** | código **antes y después** (tocar la respuesta) | middleware (antes + después) |
| **Guard** | dejar pasar o no a una ruta | `Depends` (carpeta 06) o un middleware que corta |
| **Exception filter** | formatear errores | `exception_handler` (carpeta 10) |
| `app.enableCors()` | CORS | `CORSMiddleware` |
| `app.use(compression())` | comprimir | `GZipMiddleware` |

```ts
// Nest
@Injectable()
export class TiempoMiddleware implements NestMiddleware {
  use(req, res, next) { ...; next(); }
}
```
```python
# FastAPI
@app.middleware("http")
async def tiempo(request, call_next):
    ...
    return await call_next(request)
```

---

## Los usos del ejemplo

### 1. Medir tiempo → header `X-Tiempo`
Respuesta: `X-Tiempo: 301.7ms` (en `/lento`).

### 2. Request ID + `request.state`
`request.state` es una **"mochila"** donde el middleware guarda datos para que la ruta los lea después:

```python
# en el middleware
request.state.request_id = "76fea3a6"

# en la ruta
@app.get("/")
def inicio(request: Request):
    return {"request_id": request.state.request_id}
```
≈ `req.user = ...` en Express/Nest.

Sirve para **seguir una petición en los logs**: todas las líneas de log de esa petición llevan el mismo ID.

### 3. Cortar la petición
Si **no llamas a `call_next`**, la ruta **nunca se ejecuta**: respondes tú directamente.

```python
@app.middleware("http")
async def mantenimiento(request, call_next):
    if MODO_MANTENIMIENTO:
        return JSONResponse(status_code=503, content={"error": "en mantenimiento"})
    return await call_next(request)
```

### 4. Middleware como clase
Útil cuando necesita **configuración**:

```python
class LogMiddleware(BaseHTTPMiddleware):
    def __init__(self, app, prefijo="LOG"):
        super().__init__(app)
        self.prefijo = prefijo

    async def dispatch(self, request, call_next):
        response = await call_next(request)
        logger.info(f"[{self.prefijo}] {request.method} {request.url.path} -> {response.status_code}")
        return response

app.add_middleware(LogMiddleware, prefijo="API")
```
Log: `[API] GET /lento -> 200`

### 5. Los que ya vienen incluidos

| Middleware | Para qué | En Nest / Express |
|---|---|---|
| `CORSMiddleware` | dejar que un frontend en **otro dominio** llame a tu API | `app.enableCors()` |
| `GZipMiddleware` | **comprimir** respuestas grandes | `compression()` |
| `TrustedHostMiddleware` | aceptar solo ciertos dominios | — |
| `HTTPSRedirectMiddleware` | redirigir HTTP → HTTPS | — |

#### CORS explicado simple
Tu frontend está en `http://localhost:3000` y tu API en `http://localhost:8000`. Son **dominios distintos**, así que el navegador **bloquea** la petición, salvo que la API diga "a ese dominio lo dejo".

```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],   # "*" = todos (solo para desarrollo)
    allow_methods=["*"],
    allow_headers=["*"],
)
```

| Origen | Resultado |
|---|---|
| `http://localhost:3000` | ✅ permitido |
| `http://malo.com` | ❌ el navegador lo bloquea |

---

## ⚠️ El orden importa: es una cebolla

**El ÚLTIMO middleware que añades es el PRIMERO que se ejecuta** (es el de más afuera).

```
Código (orden en que se añaden):     Ejecución (de afuera hacia adentro):
  1. medir_tiempo                      CORS
  2. request_id                         └ GZip
  3. mantenimiento                         └ Log
  4. LogMiddleware                            └ mantenimiento
  5. GZipMiddleware                              └ request_id
  6. CORSMiddleware                                 └ medir_tiempo
                                                       └ RUTA
```

Por eso **CORS se añade al final**: así es el primero en recibir la petición. Tiene que responder a las peticiones `OPTIONS` del navegador antes que nadie.

---

## ¿Middleware o `Depends`?

| Necesito... | Usar |
|---|---|
| algo en **todas** las rutas (logs, tiempos, headers, CORS) | **middleware** |
| algo en **algunas** rutas (auth, permisos, la base de datos) | **`Depends`** |
| **modificar la respuesta** (headers, comprimir) | **middleware** |
| **recibir un valor** en la ruta (el usuario logueado) | **`Depends`** |

**Regla rápida:** si es "para todo y no depende de la ruta", middleware. Si es "lo necesita esta ruta", `Depends`.

---

## Chuleta final

```
@app.middleware("http")                  → middleware como función
  async def m(request, call_next):
      ... antes ...
      response = await call_next(request)
      ... después ...
      return response

request.state.x = valor                  → pasar datos a la ruta
return JSONResponse(...) sin call_next   → cortar la petición
class M(BaseHTTPMiddleware) + dispatch   → middleware como clase
app.add_middleware(Clase, param=...)     → registrar una clase
CORSMiddleware / GZipMiddleware          → vienen incluidos
Orden: el último añadido se ejecuta primero
```
