# Resumen: threading

## La idea en una frase

Un **hilo** (thread) es un **trabajador** dentro de tu programa. Con varios hilos, mientras uno **espera** (internet, archivos), otro trabaja.

Piénsalo como una cocina con **varios cocineros**: cada uno hace su plato al mismo tiempo.

---

## ¿En qué se diferencia de asyncio?

| | asyncio | threading |
|---|---|---|
| Hilos | 1 solo | varios |
| ¿Quién cambia de tarea? | Tú, con `await` | El sistema operativo, cuando quiere |
| Código | Necesita `async`/`await` | Código **normal** |
| Librerías | Solo las async (`aiohttp`) | Cualquiera (`requests`) |
| Sirve para | Esperas | Esperas |

**Regla rápida:** si tu código o tus librerías no son async, usa threading.

---

## Las herramientas

`threading` y `concurrent.futures` ya vienen con Python, no hay que instalar nada.

| Herramienta | Qué hace | Analogía |
|---|---|---|
| `threading.Thread(target=f, args=(x,))` | Crea un hilo que ejecutará `f(x)` | Contratar un cocinero |
| `hilo.start()` | Arranca el hilo | "¡Empieza a cocinar!" |
| `hilo.join()` | Espera a que el hilo termine | Esperar a que termine su plato |
| `threading.Lock()` | Candado: solo 1 hilo a la vez en una parte del código | Un baño con llave |
| `ThreadPoolExecutor(max_workers=n)` | Grupo fijo de `n` hilos que se reparten el trabajo | Un equipo de `n` cocineros |
| `pool.map(f, lista)` | Aplica `f` a cada elemento y devuelve los resultados **en orden** | Repartir los pedidos entre el equipo |

---

## Cada una con detalle

### `threading.Thread` + `start()` + `join()`

```python
hilo = threading.Thread(target=descargar, args=("foto.jpg", 1))
hilo.start()   # empieza a trabajar ya
hilo.join()    # espero a que termine
```

- `target` → la función que ejecutará el hilo (**sin paréntesis**).
- `args` → sus argumentos, en una tupla. Con un solo argumento, lleva coma: `args=(x,)`.
- Sin `join()`, tu programa sigue de largo sin esperar al hilo.
- ⚠️ `Thread` **no devuelve** el resultado de la función. Si lo necesitas, usa `ThreadPoolExecutor`.

### `threading.Lock` → el candado

**El problema (race condition):** dos hilos tocan la **misma variable** a la vez y se pisan.

```
saldo = 0
Hilo A lee saldo → 0
Hilo B lee saldo → 0       ← lee antes de que A escriba
Hilo A escribe 0 + 1 → 1
Hilo B escribe 0 + 1 → 1   ← ¡debería ser 2!
```

**La solución:** un candado. Solo un hilo entra a la vez; los demás esperan.

```python
candado = threading.Lock()

with candado:            # cierro el candado
    valor = saldo
    saldo = valor + 1
                         # al salir, se abre solo
```

En el ejemplo, 10 hilos suman 1: **sin Lock** da `1`, **con Lock** da `10`.

### `ThreadPoolExecutor` → la forma recomendada

Es lo que más se usa en la práctica: más fácil y **sí devuelve resultados**.

```python
from concurrent.futures import ThreadPoolExecutor

with ThreadPoolExecutor(max_workers=2) as pool:
    resultados = list(pool.map(procesar, ["a", "b", "c", "d"]))
```

- `max_workers=2` → máximo 2 hilos a la vez (como el `Semaphore` de asyncio).
- `map` → resultados **en orden** (como `gather`).
- `with` → espera a que todo termine y cierra los hilos solo.

4 tareas de 1 s con 2 hilos → **≈2 s**.

---

## El GIL (por qué threading no acelera cálculos)

Python tiene un **GIL** (Global Interpreter Lock): un candado interno que deja ejecutar **código Python a un solo hilo a la vez**.

- Mientras un hilo **espera** (red, disco, `sleep`), suelta el GIL y otro trabaja → ✅ threading sirve.
- Si todos los hilos **calculan** (sumas, bucles enormes), se turnan el GIL → ❌ no va más rápido.

Para cálculos pesados → `multiprocessing` (varios procesos, cada uno con su propio GIL).

---

## Equivalencias con asyncio

| asyncio | threading |
|---|---|
| `async def` + `await` | función normal |
| `asyncio.create_task(c)` | `Thread(target=f).start()` |
| `await tarea` | `hilo.join()` |
| `asyncio.gather(...)` | `pool.map(...)` |
| `asyncio.Semaphore(n)` | `ThreadPoolExecutor(max_workers=n)` |
| `asyncio.sleep(s)` | `time.sleep(s)` |

---

## ¿Cuándo usar cada uno?

| Situación | Usar |
|---|---|
| Muchas esperas, código async | **asyncio** |
| Muchas esperas, código normal (`requests`, archivos) | **threading** |
| Cálculos pesados de CPU | **multiprocessing** |

---

## Chuleta final

```
threading.Thread(target=f, args=(x,))  → crea un hilo
hilo.start()                           → lo arranca
hilo.join()                            → espera a que termine
threading.Lock() + with candado:       → solo 1 hilo a la vez ahí
ThreadPoolExecutor(max_workers=n)      → equipo de n hilos (recomendado)
pool.map(f, lista)                     → resultados en orden
```
