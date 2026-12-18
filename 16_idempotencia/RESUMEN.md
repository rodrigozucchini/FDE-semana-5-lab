# Resumen: idempotencia

## Primero: ¿qué es idempotente?

Que hacerlo **1 vez o 5 veces deja el mismo resultado**.

- Botón de "piso 3" del ascensor: lo aprietas 5 veces y vas al 3. ✅ Idempotente.
- Botón de "comprar": lo aprietas 5 veces y compras 5. ❌ No lo es.

---

## El problema

```
Cliente ── pagar $100 ──→ Servidor   (cobra ✅)
Cliente ←──── ✂️ ──────── Servidor   (se corta internet)

Cliente: "¿se cobró? no sé, reintento"

Cliente ── pagar $100 ──→ Servidor   (cobra OTRA VEZ ❌)
```

---

## La solución

El cliente inventa una **clave única por cada pago** y la manda en un header. Si reintenta, manda **la misma**.

```
POST /pagos   Idempotency-Key: abc-123   → cobra y guarda la respuesta
POST /pagos   Idempotency-Key: abc-123   → NO cobra, devuelve la guardada
```

En el cliente:

```js
const clave = crypto.randomUUID()  // una vez por pago, NO por intento
```

---

## ¿Qué métodos lo necesitan?

| Método | ¿Ya es idempotente? | Por qué |
|---|---|---|
| `GET` | ✅ | solo lee |
| `PUT` | ✅ | reemplaza: queda igual |
| `DELETE` | ✅ | borrado sigue borrado |
| `PATCH` | ⚠️ depende | `nombre = "Ana"` sí; `saldo + 10` no |
| `POST` | ❌ | crea uno nuevo cada vez |

Úsalo en los `POST` donde repetir **duele**: pagos, pedidos, envíos de email.

---

## Qué responde el servidor

| Situación | Respuesta |
|---|---|
| Clave nueva | cobra → `201` |
| Misma clave, mismos datos | la guardada → `201`, sin cobrar |
| Misma clave, **otros** datos | `422` (es un error del cliente) |
| Misma clave, aún cobrando | `409` (espera y reintenta) |
| Falta la clave | `422` |

---

## Las 3 claves del código

1. **Reservar la clave antes de cobrar.** Si la guardas al final, dos peticiones a la vez cobran las dos.
2. **Mirar y reservar va dentro de un `Lock`**, para que solo pase una.
3. **Si la tarjeta se rechaza, se libera la clave**, porque seguro que no se cobró. Con un error raro no se libera: no sabes si se cobró y hay que revisarlo.

---

## En una app real

- Guarda las claves en **Redis o la base de datos**. En memoria se pierden al reiniciar, y el `Lock` solo sirve dentro de un proceso.
- En la base, una columna **`UNIQUE`** hace el trabajo del `Lock`.
- Guarda la clave **junto con el usuario**, para que nadie vea la respuesta de otro.
- Ponles **vencimiento** (24 horas es lo típico).

---

## Chuleta final

```
Idempotency-Key            → la crea el cliente, una por pago
clave nueva                → cobra y guarda la respuesta
misma clave, mismos datos  → devuelve la guardada
misma clave, otros datos   → 422
misma clave, en proceso    → 409
reservar ANTES de cobrar   → evita el doble cobro
```
