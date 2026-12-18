# Resumen: arquitectura por capas

## La idea en una frase

Separar el código en **capas**, donde cada una hace **una sola cosa** y solo llama a la de **abajo**.

Como un restaurante:

| Restaurante | Capa | Qué hace | Nest |
|---|---|---|---|
| Mesero | `router.py` | recibe el pedido y entrega el plato (HTTP) | Controller |
| Cocinero | `servicio.py` | sabe las recetas (reglas) | Service |
| Despensa | `repositorio.py` | guarda y saca cosas (base de datos) | Repository |

El mesero no cocina, y la despensa no decide el menú.

---

## El camino de una petición

```
POST /productos/1/comprar  {"cantidad": 10}
        ↓
router        lee el id y la cantidad
        ↓
servicio      ¿hay stock? ¿lleva descuento?
        ↓
repositorio   UPDATE productos SET stock = ...
        ↓
        ... y la respuesta vuelve por el mismo camino
```

---

## Los archivos

```
18_capas/
├── main.py              arranca la app y traduce errores a HTTP
├── router.py            capa 1: HTTP
├── servicio.py          capa 2: reglas
├── repositorio.py       capa 3: base de datos
├── esquemas.py          los datos que viajan entre capas
├── errores.py           errores del negocio
└── probar_servicio.py   prueba las reglas sin servidor ni base
```

---

## ¿Dónde pongo esto?

| Código | Capa |
|---|---|
| Rutas, status, headers | router |
| "Desde 10 unidades, 10% de descuento" | servicio |
| `SELECT`, `UPDATE` | repositorio |
| `if cantidad > stock` | servicio |
| `SinStock` → `409` | `main.py` |

**Truco:** si mañana lo usas desde la consola en vez de HTTP, ¿esa línea sigue haciendo falta? Si sí y no es SQL, va en el **servicio**.

---

## Errores comunes

- ❌ `raise HTTPException` en el servicio → lanza un error propio (`SinStock`).
- ❌ SQL en el router → va en el repositorio.
- ❌ Reglas en el repositorio → solo guarda y busca.
- ❌ El servicio crea su repositorio → que lo **reciba** en el `__init__`.

---

## ¿Qué ganas?

- **Probar fácil:** le pasas un repositorio falso y pruebas las reglas al instante.
- **Cambiar fácil:** si cambias de base, solo tocas el repositorio.
- **Encontrar fácil:** sabes en qué archivo está cada cosa.

**¿Cuándo no?** En una API de 3 rutas sin reglas es demasiado: el servicio solo pasaría la llamada.

---

## Chuleta final

```
router       → HTTP
servicio     → reglas (sin HTTP ni SQL)
repositorio  → base de datos (no decide)
router → servicio → repositorio   (nunca al revés)
```
