# Resumen: paginación por cursor

## Primero: ¿qué es paginar?

Si tienes un millón de posts, no los mandas todos juntos: los das **por partes**. Para eso la base necesita saber **desde dónde seguir**, y hay dos formas de decírselo.

Imagina que lees un libro y quieres seguir mañana:

### Offset = contar cuántos te saltas

**Offset** significa "desplazamiento": cuántas filas **saltarse** desde el principio.

> "Sáltate las primeras 20 hojas y dame 10."

```
Posts:   25 24 23 22 21 | 20 19 18 17 16 | 15 14 ...
         └─ me salto 5 ─┘ └── dame 5 ───┘
         OFFSET 5          LIMIT 5
```

Es la típica "página 1, 2, 3". La cuenta es `offset = (página - 1) * límite`: la página 3 de 10 en 10 se salta 20.

### Cursor = un marcapáginas

Un **cursor** es una señal que apunta al **último que viste**.

> "Dame 10 a partir de donde dejé el marcapáginas."

```
Posts:   25 24 23 22 21 | 20 19 18 17 16 | 15 14 ...
                      ↑   └── dame 5 ───┘
                   cursor = "me quedé en el 21"
```

No cuenta nada: va directo a ese punto y sigue.

### La diferencia

| | Offset | Cursor |
|---|---|---|
| Qué le dices a la base | **cuántos** saltarse | **después de cuál** seguir |
| Ejemplo | `?pagina=2` | `?cursor=WyIyMDI2...` |
| Si llega un post nuevo arriba | la cuenta se corre ❌ | el marcapáginas no se mueve ✅ |

---

## La idea en una frase

En vez de pedir "la página 3", pides **"los 10 que van después de este"**. El **cursor** es el **marcapáginas** que dice dónde te quedaste.

```
GET /posts?limite=10             → 10 posts + "siguiente": "WyIyMDI2..."
GET /posts?cursor=WyIyMDI2...    → los 10 que siguen
                                 → "siguiente": null  = se acabó
```

---

## Los dos problemas del offset

### 1. Repite datos si alguien publica mientras lees

Pides la página 1, alguien publica un post y pides la página 2:

| | Página 1 | Página 2 |
|---|---|---|
| **Offset** | 25, 24, 23, 22, **21** | **21**, 20, 19, 18, 17 ❌ repite el 21 |
| **Cursor** | 25, 24, 23, 22, 21 | 20, 19, 18, 17, 16 ✅ |

### 2. Es lento en páginas altas

`OFFSET 900000` obliga a la base a recorrer 900.000 filas para tirarlas. El cursor salta directo gracias al índice.

Medido con 1 millón de posts en SQLite, saltando 900.000:

| | Tiempo |
|---|---|
| Offset | 27 ms |
| Cursor | 0,06 ms |

---

## Cómo funciona

```sql
-- Offset
ORDER BY creado DESC, id DESC LIMIT 10 OFFSET 20

-- Cursor
WHERE (creado, id) < ('2026-01-08', 15)
ORDER BY creado DESC, id DESC LIMIT 10
```

Las 4 claves:

1. **El cursor lleva `creado` e `id`.** Si dos posts tienen la misma fecha, el `id` desempata. Solo con la fecha te saltarías posts.
2. **Se pide uno de más** (`LIMIT limite + 1`). Si viene, hay otra página.
3. **Se codifica en base64** para que el cliente no lo arme a mano. ⚠️ No es cifrado: no pongas secretos.
4. **Hace falta un índice** en `(creado, id)`. Sin él, también es lento.

---

## ¿Cuál uso?

| | Offset | Cursor |
|---|---|---|
| Saltar a la página 7 | ✅ | ❌ |
| Datos que cambian mucho | ❌ repite o se salta | ✅ |
| Millones de filas | ❌ lento | ✅ |
| Dificultad | fácil | media |
| Ideal para | panel de admin | scroll infinito, feeds, APIs públicas |

---

## Chuleta final

```
GET /posts?cursor=<siguiente>   → la página que sigue
siguiente = null                → no hay más
WHERE (creado, id) < (?, ?)     → "después de este" (orden DESC)
LIMIT limite + 1                → saber si hay más
índice en (creado, id)          → para que sea rápido
```
