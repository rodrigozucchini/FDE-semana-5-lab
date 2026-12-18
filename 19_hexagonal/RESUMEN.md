# Resumen: arquitectura hexagonal

## La idea en una frase

El negocio va en el **centro** y no depende de nadie. Lo de afuera (API, base de datos) **se enchufa** a él.

También se llama **puertos y adaptadores**, que es un nombre más claro: lo del hexágono es solo por el dibujo.

---

## Puerto y adaptador

Piensa en un enchufe de pared:

| | Qué es | En el código | TypeScript |
|---|---|---|---|
| **Puerto** | el enchufe: "necesito esto" | `RepositorioProductos` | `interface` |
| **Adaptador** | lo que enchufas: "yo lo hago así" | `ProductosSqlite`, `ProductosMemoria` | `class implements` |

```
   ENTRADA              CENTRO                 SALIDA
(quién me llama)       (reglas)             (a quién uso)

API     ──┐                               ┌── SQLite
          ├──→   dominio  ──→  PUERTO  ←──┤
consola ──┘                               └── memoria
```

---

## ¿Qué cambia con la carpeta 18?

Casi todo es igual. Cambia **una cosa**: qué pide el servicio.

```python
# 18 capas: pide la clase concreta
from repositorio import ProductoRepositorio        # ← importa SQLite
def __init__(self, repo: ProductoRepositorio)

# 19 hexagonal: pide el puerto
from dominio.puertos import RepositorioProductos   # ← una interfaz suya
def __init__(self, repo: RepositorioProductos)
```

| | Capas | Hexagonal |
|---|---|---|
| Quién depende de quién | reglas → base | base → reglas |
| El servicio conoce SQLite | ✅ sí | ❌ no |
| Archivos | menos | más |

A esto se le llama **inversión de dependencias** (la "D" de SOLID).

---

## `Protocol`: la interfaz de Python

```python
class RepositorioProductos(Protocol):
    def buscar(self, id: int) -> Producto | None: ...
    def guardar(self, producto: Producto) -> None: ...
```

No se escribe `implements`: si una clase tiene esos métodos, **sirve**.

⚠️ Python no lo revisa al ejecutar. Lo revisan el editor o `mypy`.

---

## Los archivos

```
19_hexagonal/
├── dominio/                  EL CENTRO: Python puro
│   ├── modelos.py            Producto, Ticket
│   ├── errores.py            SinStock...
│   ├── puertos.py            la interfaz
│   └── servicio.py           las reglas
├── adaptadores/              LO DE AFUERA
│   ├── entrada_api.py        FastAPI
│   ├── salida_sqlite.py      guarda en SQLite
│   └── salida_memoria.py     guarda en un diccionario
├── main.py                   enchufa: API + SQLite
└── consola.py                enchufa: consola + memoria
```

**Para saber si está bien hecho:** mira los imports de `dominio/`. Si aparece `fastapi` o `sqlite3`, algo está mal.

---

## ¿Cuándo lo uso?

| Situación | Mejor |
|---|---|
| CRUD o API chica | capas (18) |
| Muchas reglas de negocio | hexagonal |
| Varias entradas (API, consola, colas) | hexagonal |
| Puedes cambiar de proveedor (pagos, emails) | hexagonal |

**Consejo:** empieza con capas. Pasar a hexagonal después es fácil: agregas el puerto.

---

## Chuleta final

```
dominio      → reglas, no importa nada de afuera
puerto       → qué necesito   (Protocol ≈ interface)
adaptador    → cómo se hace   (SQLite, memoria, FastAPI)
main.py      → enchufa las piezas
adaptadores → dominio         (nunca al revés)
```
