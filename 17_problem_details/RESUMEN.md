# Resumen: errores con Problem Details

## La idea en una frase

**Problem Details** es el formato **estándar** para los errores de una API (RFC 9457), para no inventar uno distinto cada vez.

```
Content-Type: application/problem+json
```
```json
{
  "type": "https://mi-api.com/errores/sin-stock",
  "title": "No hay stock suficiente",
  "status": 409,
  "detail": "Pediste 10 y quedan 3",
  "instance": "/compras",
  "disponible": 3
}
```

---

## Los 5 campos

| Campo | Qué dice | ¿Cambia cada vez? |
|---|---|---|
| `type` | qué **tipo** de error es (una URL) | no |
| `title` | el error en pocas palabras | no |
| `status` | el código HTTP | no |
| `detail` | qué pasó **esta vez** | sí |
| `instance` | dónde pasó | sí |

Puedes **agregar campos tuyos**, como `disponible` o la lista `errores`.

**Sobre `type`:**
- Es un **identificador**. No hace falta que la URL abra, pero ideal si lleva a una página que explica el error.
- `about:blank` significa "nada especial, mira el status".

---

## ¿Para qué sirve `type` si ya está `status`?

Porque un mismo status puede ser varias cosas. Un `409` puede ser "sin stock" o "email repetido":

```js
if (error.type.endsWith("/sin-stock")) {
  mostrar(`Solo quedan ${error.disponible}`)
}
```

⚠️ El cliente compara el `type`, **nunca** el `detail`: ese texto es para personas y puede cambiar.

---

## ¿Qué cambia con la carpeta 10?

La técnica es la misma (handlers). Solo cambia el formato:

| Carpeta 10 (inventado) | Problem Details (estándar) |
|---|---|
| `codigo` | `type` |
| `mensaje` | `detail` |
| `ruta` | `instance` |
| no tenía | `title` y `status` |
| `application/json` | `application/problem+json` |

---

## Cómo se hace

Una función `problema()` arma la respuesta, y todos los handlers la usan:

```
AppError (los tuyos)     ─┐
HTTPException, 404, 405  ─┤
validación de pydantic   ─┼─→ problema() → application/problem+json
bugs (500)               ─┘
```

Para un error nuevo, solo creas una clase:

```python
class SinStock(AppError):
    status = 409
    type = "https://mi-api.com/errores/sin-stock"
    title = "No hay stock suficiente"

raise SinStock("Pediste 10 y quedan 3", disponible=3)
```

⚠️ En los `500` nunca mandes el error real al cliente: va al log.

⚠️ `/docs` sigue mostrando el formato de error 422 de FastAPI, no este. La respuesta real sí sale bien.

---

## Chuleta final

```
type      → qué tipo de error (para el código)
title     → el tipo en palabras
status    → código HTTP
detail    → qué pasó esta vez (para personas)
instance  → dónde pasó
application/problem+json → el Content-Type
```
