# Resumen: versionado de APIs

## La idea en una frase

**Versionar** es dejar la API vieja como está y poner los cambios que rompen en una **versión nueva**, para no romper a quien ya la usa.

```
GET /v1/usuarios/1  →  {"id": 1, "nombre": "Ana García"}
GET /v2/usuarios/1  →  {"id": 1, "nombre": "Ana", "apellido": "García"}
```

---

## ¿Cuándo hace falta una versión nueva?

Solo si el cambio **rompe** a los clientes:

| Cambio | ¿Versión nueva? |
|---|---|
| Agregar un campo a la respuesta | ❌ no |
| Agregar una ruta | ❌ no |
| Agregar un parámetro **opcional** | ❌ no |
| Quitar o renombrar un campo | ✅ sí |
| Cambiar el tipo o significado de un campo | ✅ sí |
| Hacer **obligatorio** un parámetro | ✅ sí |

**Consejo:** crea las menos posibles. Cada versión es código que tienes que mantener.

---

## ¿Dónde se pone la versión?

| Forma | Ejemplo | Opinión |
|---|---|---|
| **URL** | `/v1/usuarios` | ✅ la más simple y común; se ve y se prueba fácil |
| **Header** | `X-API-Version: 1` | URL limpia, pero no se ve en el navegador |
| **Query** | `/usuarios?version=1` | fácil de olvidar |

---

## Cómo se hace

```python
router_v1 = APIRouter(prefix="/v1", tags=["v1"], deprecated=True)
router_v2 = APIRouter(prefix="/v2", tags=["v2"])
```

**Clave:** no copies toda la lógica. Las dos versiones llaman a la **misma función** y solo cambia el **esquema** de salida:

```
/v1 → UsuarioV1 ─┐
                 ├─ buscar_usuario()
/v2 → UsuarioV2 ─┘
```

| Nest | FastAPI |
|---|---|
| `app.enableVersioning(...)` | no hace falta nada |
| `@Controller({ path, version: '1' })` | `APIRouter(prefix="/v1")` |

---

## Cómo apagar una versión vieja

1. Sacas la `v2`. La `v1` sigue funcionando.
2. Marcas la `v1` como obsoleta: `deprecated=True` y estos headers:

| Header | Qué dice |
|---|---|
| `Deprecation: @1767225600` | desde cuándo está obsoleta |
| `Sunset: Thu, 31 Dec 2026 23:59:59 GMT` | cuándo se apaga |

3. Miras en los logs quién la sigue usando y le avisas.
4. Pasada la fecha, la borras (o respondes **410 Gone**).

---

## Chuleta final

```
APIRouter(prefix="/v1")       → un router por versión
cambio que rompe              → versión nueva
cambio que solo agrega        → misma versión
lógica compartida             → solo cambian los esquemas
Deprecation / Sunset          → avisar antes de apagar
```
