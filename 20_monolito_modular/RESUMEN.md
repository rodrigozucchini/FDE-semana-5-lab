# Resumen: monolito modular

## La idea en una frase

**Un solo programa**, dividido en **módulos** que solo se hablan por la **puerta**.

Como un edificio de oficinas: es un solo edificio, pero si necesitas algo de contabilidad, tocas la puerta. No entras a revolver sus cajones.

---

## Los tres caminos

| | Monolito "espagueti" | **Monolito modular** | Microservicios |
|---|---|---|---|
| Programas | 1 | **1** | muchos |
| Orden | todos importan de todos | **módulos con puerta** | separados a la fuerza |
| Se comunican por | imports | **funciones y eventos** | red (HTTP, colas) |
| Desplegar | fácil | **fácil** | difícil |

El modular te da el orden de los microservicios **sin** sus problemas de red.

---

## Las 3 reglas

1. **Solo se usa la puerta** (`__init__.py`) de otro módulo.
2. **Cada módulo es dueño de sus datos.** Pedidos no lee la tabla de productos: se lo pide.
3. **Sin círculos.** Si pedidos usa productos, productos no usa pedidos.

```python
from modulos import productos                        # ✅ la puerta
productos.descontar_stock(1, 2)

from modulos.productos.repositorio import guardar    # ❌ te metiste adentro
```

⚠️ Python **no lo impide**. Por eso está `revisar_limites.py` (en un proyecto real: `import-linter`).

---

## ¿Llamada o evento?

```
pedidos ──(llamada)──→ productos     "descuenta stock"
pedidos ──(evento)───→ avisos        "se creó un pedido"
```

| | Llamada | Evento |
|---|---|---|
| ¿Necesito la respuesta? | sí | no |
| ¿Sé quién lo recibe? | sí | no |
| Si falla | falla el pedido | el pedido sigue |

Lo bueno del evento: si mañana agregas `estadisticas`, escucha `PedidoCreado` y **no tocas** pedidos.

⚠️ Estos eventos viven en memoria: si la app se cae, se pierden. Si no puedes perderlos, se usa una cola o se guardan en la base.

---

## Los archivos

```
20_monolito_modular/
├── main.py                 une los módulos
├── compartido/eventos.py   publicar y escuchar
├── modulos/
│   ├── productos/
│   │   ├── __init__.py     LA PUERTA
│   │   ├── router.py       ┐
│   │   ├── servicio.py     ├ privado (las capas de la 18)
│   │   └── repositorio.py  ┘
│   ├── pedidos/            igual, más eventos.py
│   └── avisos/             solo escucha eventos
└── revisar_limites.py      revisa que nadie se salte la puerta
```

| Nest | Aquí |
|---|---|
| `@Module` | carpeta en `modulos/` |
| `exports: [...]` | `__init__.py` |
| `imports: [...]` | `from modulos import productos` |
| `EventEmitter` / `@OnEvent` | `publicar` / `escuchar` |

---

## Capas, hexagonal y modular, ¿cuál?

No compiten, se **combinan**:

- **Modular** → cómo divido la **app** (productos, pedidos...).
- **Capas o hexagonal** → cómo ordeno **por dentro** cada módulo.

**Consejo:** empieza con un monolito modular y capas. Pasa un módulo a microservicio solo si hace falta de verdad (por ejemplo, necesita escalar aparte). Con las puertas bien puestas, es mucho más fácil.

---

## Chuleta final

```
módulo        → una parte del negocio, con sus datos
__init__.py   → la puerta: lo único público
llamada       → necesito la respuesta
evento        → solo aviso
main.py       → une los módulos
```
