# Resumen: background tasks

## La idea en una frase

Una **background task** es una función que se ejecuta **después de enviar la respuesta**. El usuario no espera.

Piénsalo como un **restaurante**: te dan la cuenta y te vas; los platos los lavan después.

```
Sin background:  petición → ruta → email (2 s) → respuesta     😴 espera 2 s
Con background:  petición → ruta → respuesta → email (2 s)     ⚡ al instante
```

---

## La forma básica

```python
@app.post("/registro")
def registro(email: str, tareas: BackgroundTasks):
    tareas.add_task(enviar_email, email, "bienvenido")
    return {"mensaje": "registrado"}
```

| Pieza | Qué hace |
|---|---|
| `tareas: BackgroundTasks` | FastAPI te da la lista de tareas |
| `add_task(f, a, b)` | apunta `f(a, b)` para después de responder |

⚠️ La función va **sin paréntesis**:
```python
tareas.add_task(enviar_email, email)     # ✅ la apunta
tareas.add_task(enviar_email(email))     # ❌ la ejecuta YA y el usuario espera
```

---

## Reglas

- **Varias tareas** van en orden, una detrás de otra. Si una falla, las siguientes **no se ejecutan**.
- **Si falla, el usuario no se entera**: ya recibió su 200. Usa `try/except` dentro de la tarea y guarda el error en el log.
- **`def` o `async def`**: con `def` corre en otro hilo. Con `async def` no uses `time.sleep`, porque congela toda la app.
- **Se pierden si la app se cae**: viven en memoria y no se reintentan.

---

## ¿Cuándo usar cada cosa?

| Necesito... | Usar |
|---|---|
| algo corto después de responder (email, log) | **`BackgroundTasks`** |
| algo que corre siempre mientras la app vive | **lifespan** + `create_task` (12) |
| algo importante, con reintentos (pagos) | **una cola**: Celery, ARQ, Dramatiq |
| cálculos pesados (video, informes grandes) | **una cola**, en otro proceso |

**Regla rápida:** si no pasa nada grave porque se pierda, `BackgroundTasks`. Si no se puede perder, una cola.

---

## Nest vs FastAPI

| Nest | FastAPI |
|---|---|
| lanzar la promesa sin `await` | `BackgroundTasks` |
| BullMQ (`@nestjs/bullmq`) + Redis | Celery / ARQ + Redis |
| `@Cron()` (`@nestjs/schedule`) | APScheduler |

---

## Chuleta final

```
def ruta(tareas: BackgroundTasks)   → pedir la lista de tareas
tareas.add_task(f, a, b)            → ejecutar f(a, b) después de responder
try/except dentro de la tarea       → para no perder el error
algo que no se puede perder         → una cola (Celery, ARQ)
```
