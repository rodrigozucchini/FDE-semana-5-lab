# Resumen: async / await / asyncio

## La idea en una frase

Cuando tu programa **espera** algo (internet, un archivo, una base de datos), con asyncio puede **avanzar con otra tarea** en vez de quedarse parado.

Piénsalo como un cocinero: pone el agua a hervir y, **mientras espera**, corta las verduras. No se queda mirando la olla.

---

## Las palabras clave del lenguaje

### `async def` → crea una corrutina
Una **corrutina** es una función que se puede **pausar y continuar**.

```python
async def saludar():
    return "hola"
```

⚠️ Llamarla (`saludar()`) **no la ejecuta**. Solo te da un objeto "corrutina" que hay que esperar con `await`.

### `await` → espera sin bloquear
"Espera a que esto termine, y **mientras tanto deja trabajar a otras tareas**".

```python
resultado = await saludar()
```

Solo se puede usar **dentro** de una función `async def`.

---

## La librería `asyncio`

`asyncio` es la librería (ya viene con Python, no hay que instalar nada) que **organiza** todas las corrutinas. Por dentro tiene un **event loop** (bucle de eventos): el "jefe" que decide qué tarea corre en cada momento.

| Función | Qué hace | Analogía |
|---|---|---|
| `asyncio.run(main())` | Arranca el event loop, ejecuta `main()` y lo cierra | Abrir la cocina, cocinar y cerrar |
| `asyncio.sleep(s)` | Espera `s` segundos **sin bloquear** | "Mientras hierve, hago otra cosa" |
| `asyncio.gather(a, b, c)` | Ejecuta varias corrutinas **a la vez** y devuelve una lista con los resultados | Poner 3 ollas al fuego juntas |
| `asyncio.create_task(c)` | Lanza una corrutina **en segundo plano** y te deja seguir | Encargarle algo a un ayudante y seguir con lo tuyo |
| `asyncio.wait_for(c, timeout=s)` | Igual que `await`, pero la cancela si tarda más de `s` segundos | "Si en 5 minutos no está, lo tiro" |
| `asyncio.TimeoutError` | El error que lanza `wait_for` cuando se pasa el tiempo | La alarma del temporizador |
| `asyncio.Semaphore(n)` | Deja correr como máximo `n` tareas a la vez | Un portero que solo deja entrar a `n` personas |

---

## Cada una con detalle

### `asyncio.run()`
Es la **puerta de entrada**. Pasa de código normal a código async. Normalmente se usa **una sola vez**, al final del archivo:

```python
if __name__ == "__main__":
    asyncio.run(main())
```

### `asyncio.sleep()`
Simula una espera (como si fuera una petición a internet).

```python
await asyncio.sleep(1)   # ✅ correcto: deja trabajar a otras tareas
time.sleep(1)            # ❌ MAL dentro de async: congela TODO
```

### `asyncio.gather()`
Lanza varias corrutinas **juntas** y espera a que terminen **todas**.

```python
resultados = await asyncio.gather(
    saludar("Ana"),   # 1 s
    saludar("Luis"),  # 1 s
    saludar("Marta"), # 1 s
)
# Tarda ≈1 s en total, no 3 s
# resultados = ["saludo para Ana", "saludo para Luis", "saludo para Marta"]
```

Los resultados vienen **en el mismo orden** en que las pasaste.

### `asyncio.create_task()`
Pone una corrutina a correr **ya**, en segundo plano. Tú sigues con tu código y recoges el resultado **cuando quieras** con `await`.

```python
tarea = asyncio.create_task(descargar("foto.jpg", 2))  # empieza a descargar
print("Hago otra cosa mientras...")                     # sigo trabajando
foto = await tarea                                      # ahora recojo el resultado
```

**¿`gather` o `create_task`?**
- `gather` → "lanza todas estas y dame los resultados juntos".
- `create_task` → "lanza esta, yo sigo haciendo cosas, y luego vuelvo a por ella".

### `asyncio.wait_for()`
Pone un **límite de tiempo**.

```python
try:
    await asyncio.wait_for(descargar("gigante.zip", 5), timeout=1)
except asyncio.TimeoutError:
    print("Tardó demasiado")
```

### `asyncio.Semaphore()`
Limita cuántas tareas corren **a la vez**.

**¿Qué problema resuelve?**
Con `gather` puedes lanzar 1000 peticiones juntas. Pero si una API solo aguanta 10 a la vez, te bloquea o se cae. El semáforo dice: "lanza todas, pero que solo **trabajen 10 al mismo tiempo**".

**¿Cómo funciona?**
Piensa en una discoteca con un portero y `n` entradas:

1. Llega una tarea y pide entrar (`async with semaforo:`).
2. Si hay sitio, entra y hace su trabajo.
3. Si está lleno, **espera en la fila**, sin bloquear al resto del programa.
4. Cuando una tarea termina y sale del bloque, deja su sitio libre y entra la siguiente de la fila.

**Partes:**
- `asyncio.Semaphore(2)` → crea el portero con 2 entradas.
- `async with semaforo:` → "pido entrar y, al terminar, salgo". La salida es automática, aunque haya un error.

```python
semaforo = asyncio.Semaphore(2)   # máximo 2 a la vez

async def descargar(n):
    async with semaforo:           # pide entrada; si está lleno, espera
        await asyncio.sleep(1)     # al salir del bloque, libera la entrada

await asyncio.gather(*(descargar(i) for i in range(6)))
# 6 tareas, de 2 en 2 → ≈3 s
```

**Qué pasa paso a paso:**
```
segundo 0 → entran 0 y 1        (2, 3, 4, 5 esperan)
segundo 1 → salen 0 y 1, entran 2 y 3
segundo 2 → salen 2 y 3, entran 4 y 5
segundo 3 → terminan todas
```

**Sin semáforo** tardaría 1 s (las 6 a la vez). **Con semáforo** tarda 3 s, pero nunca hay más de 2 corriendo juntas.

**¿Cuándo usarlo?** Para APIs con límite de peticiones, scraping de muchas páginas o conexiones a una base de datos.

---

## Extra: `time.perf_counter()`
No es de asyncio, es de la librería `time`. Es un **cronómetro** para medir cuánto tarda algo:

```python
inicio = time.perf_counter()
# ... código ...
print(time.perf_counter() - inicio)  # segundos transcurridos
```

---

## Flujo típico de un programa async

```
asyncio.run(main())
      │
      ▼
async def main()
      │
      ├── await algo()                  → una cosa detrás de otra
      ├── await asyncio.gather(a, b)    → varias a la vez
      └── t = asyncio.create_task(c)    → en segundo plano
          ...
          await t                       → recojo el resultado
```

---

## ¿Cuándo usar async?

✅ **Sí**: cuando hay muchas **esperas** → peticiones HTTP, APIs, bases de datos, leer o escribir archivos, bots, servidores web.

❌ **No**: cálculos pesados de CPU (procesar imágenes, matemáticas grandes). Ahí async no ayuda; usa `multiprocessing`.

---

## Chuleta final

```
async def f()            → define una corrutina
await x                  → espera x sin bloquear
asyncio.run(main())      → arranca todo
asyncio.sleep(s)         → espera async
asyncio.gather(a, b)     → varias a la vez, resultados en lista
asyncio.create_task(c)   → lanza en segundo plano
asyncio.wait_for(c, t)   → await con tiempo límite
asyncio.Semaphore(n)     → máximo n tareas a la vez
```
