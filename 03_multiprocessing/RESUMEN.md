# Resumen: multiprocessing

## La idea en una frase

Un **proceso** es una **copia completa de Python**. Con multiprocessing, tu programa crea varias copias que trabajan **realmente a la vez**, cada una en un **núcleo** distinto de tu CPU.

Piénsalo como **varias cocinas separadas**, cada una con su cocinero y **su propio cuchillo**.

---

## ¿Por qué existe si ya hay threading?

Por el **GIL**: en threading solo **un hilo** ejecuta código Python a la vez, así que los cálculos no van más rápido.

Cada proceso tiene **su propio GIL**, así que los cálculos sí se reparten de verdad.

Resultado del ejemplo (4 cálculos pesados, CPU de 4 núcleos):

| Forma | Tiempo |
|---|---|
| Secuencial | 1.0 s |
| Hilos | 1.0 s ❌ (no mejora) |
| Procesos | 0.4 s ✅ |

---

## Las herramientas

`multiprocessing` y `concurrent.futures` ya vienen con Python.

| Herramienta | Qué hace | Analogía |
|---|---|---|
| `multiprocessing.Process(target=f, args=(x,))` | Crea un proceso que ejecutará `f(x)` | Abrir otra cocina |
| `p.start()` | Lo arranca | "¡Empieza a cocinar!" |
| `p.join()` | Espera a que termine | Esperar su plato |
| `ProcessPoolExecutor()` | Grupo de procesos que se reparten el trabajo | Una cadena de cocinas |
| `pool.map(f, lista)` | Aplica `f` a cada elemento y devuelve los resultados **en orden** | Repartir pedidos |
| `multiprocessing.cpu_count()` | Cuántos núcleos tiene tu CPU | Cuántas cocinas caben |
| `os.getpid()` | El número (ID) del proceso actual | El número de cada cocina |

---

## Cada una con detalle

### `Process` + `start()` + `join()`
Se usa **igual que `threading.Thread`**:

```python
p = multiprocessing.Process(target=calcular, args=(5_000_000,))
p.start()
p.join()
```

⚠️ Igual que `Thread`, **no devuelve** el resultado. Si lo necesitas, usa el pool.

### `ProcessPoolExecutor` → la forma recomendada
Igual que `ThreadPoolExecutor`, pero con procesos:

```python
from concurrent.futures import ProcessPoolExecutor

with ProcessPoolExecutor() as pool:
    resultados = list(pool.map(calcular, [N, N, N, N]))
```

- Sin `max_workers` → usa tantos procesos como núcleos tengas.
- `map` → resultados **en orden**.

---

## ⚠️ Las 3 reglas importantes

### 1. `if __name__ == "__main__":` es **obligatorio**
Cada proceso nuevo puede volver a leer tu archivo. Sin este `if`, cada copia crearía más procesos sin fin (en Windows y macOS da error).

```python
if __name__ == "__main__":
    main()
```

### 2. Los procesos **no comparten variables**
Cada proceso tiene **su propia memoria** (una copia).

```python
contador = 0
# el proceso hijo hace contador += 1 → en el hijo vale 1
# en el proceso principal sigue valiendo 0
```

- Lo bueno: no hay race conditions, así que **no hace falta `Lock`**.
- Lo malo: para pasar datos hay que **devolverlos** (con `pool.map`), no usar variables globales.

### 3. Las funciones van **arriba del todo** del archivo
Python tiene que **mandar** la función al otro proceso, y solo sabe hacerlo con funciones normales definidas a nivel del archivo.

```python
def calcular(n): ...                   # ✅
pool.map(lambda n: n * 2, lista)       # ❌ las lambdas no funcionan
```

---

## Desventajas

- **Crear un proceso es caro** (arranca un Python entero). Para tareas cortitas puede ir más lento.
- **Gasta más memoria** (cada proceso es una copia).
- Pasar datos entre procesos tiene un coste: se copian.

---

## Comparación de los 3

| | asyncio | threading | multiprocessing |
|---|---|---|---|
| Qué crea | tareas (1 hilo) | hilos | procesos |
| GIL | 1 | 1 compartido | 1 por proceso |
| Comparten memoria | sí | sí (cuidado: Lock) | **no** |
| Coste de crear | muy bajo | bajo | **alto** |
| Sirve para | esperas | esperas | **cálculos** |
| Forma fácil | `gather` | `ThreadPoolExecutor` | `ProcessPoolExecutor` |

**Truco:** `ThreadPoolExecutor` y `ProcessPoolExecutor` se usan **igual**. Cambiando una palabra pasas de hilos a procesos.

---

## Chuleta final

```
multiprocessing.Process(target=f, args=(x,))  → crea un proceso
p.start() / p.join()                          → arrancar / esperar
ProcessPoolExecutor()                         → grupo de procesos (recomendado)
pool.map(f, lista)                            → resultados en orden
multiprocessing.cpu_count()                   → núcleos de tu CPU
if __name__ == "__main__":                    → OBLIGATORIO
```
