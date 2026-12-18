# Resumen: esquemas Pydantic (≈ DTOs de Nest)

## La idea en una frase

Un **esquema** es una **clase que describe cómo tienen que ser los datos**: qué campos hay, de qué tipo y qué reglas cumplen.

Pydantic hace 3 cosas con él:

| Qué hace | Ejemplo | En Nest |
|---|---|---|
| **Valida** | `edad=15` con mínimo 18 → error | `class-validator` |
| **Convierte** | `"10.5"` → `10.5` | `class-transformer` |
| **Serializa** | objeto → dict / JSON | `instanceToPlain()` |

En Nest necesitas **DTO + class-validator + class-transformer + ValidationPipe**. En Python, pydantic lo hace **todo solo**.

---

## Ejecutar

```bash
python main.py          # ejemplos de pydantic, sin servidor
fastapi dev main.py     # la API → http://127.0.0.1:8000/docs
```

---

## 1. Esquema básico

```ts
// Nest
export class ProductoDto {
  @IsString() nombre: string;
  @IsNumber() precio: number;
  @IsOptional() @IsBoolean() activo?: boolean = true;
}
```
```python
# Pydantic
class Producto(BaseModel):
    nombre: str                      # obligatorio
    precio: float                    # obligatorio
    activo: bool = True              # opcional, con valor por defecto
    descripcion: str | None = None   # opcional, puede ser None
```

**Regla clave:** si un campo **no tiene `=`**, es **obligatorio**. Si tiene `=`, es **opcional**.

En pydantic **el tipo ya es la validación**: `nombre: str` equivale a `@IsString()`.

---

## 2. Reglas con `Field` (≈ decoradores de class-validator)

```python
class Usuario(BaseModel):
    nombre: str = Field(min_length=2, max_length=50)
    email: EmailStr
    edad: int = Field(ge=18, le=120)
    rol: Rol = Rol.cliente
```

| Pydantic | class-validator |
|---|---|
| `str`, `int`, `float`, `bool` | `@IsString()`, `@IsInt()`, `@IsNumber()`, `@IsBoolean()` |
| `Field(min_length=2)` | `@MinLength(2)` |
| `Field(max_length=50)` | `@MaxLength(50)` |
| `Field(ge=18)` (mayor o igual) | `@Min(18)` |
| `Field(le=120)` (menor o igual) | `@Max(120)` |
| `Field(gt=0)` / `Field(lt=100)` | mayor que / menor que (estricto) |
| `Field(pattern=r"^\d+$")` | `@Matches(/^\d+$/)` |
| `EmailStr` | `@IsEmail()` |
| `Enum` | `@IsEnum()` |
| `str \| None = None` | `@IsOptional()` |
| `list[str]` | `@IsArray() @IsString({ each: true })` |

---

## 3. Un esquema para cada cosa: Crear / Actualizar / Respuesta

Lo normal es **no usar un solo esquema para todo**:

```
UsuarioBase           ← campos comunes (nombre, email, edad, rol)
├── UsuarioCrear      ← + password            (lo que ENTRA al crear)
└── UsuarioRespuesta  ← + id, SIN password    (lo que SALE)

UsuarioActualizar     ← todo opcional         (PATCH)
```

| Esquema | Para qué | En Nest |
|---|---|---|
| `UsuarioCrear(UsuarioBase)` | lo que llega en el `POST` | `CreateUsuarioDto` |
| `UsuarioActualizar` | lo que llega en el `PATCH` (todo opcional) | `PartialType(CreateUsuarioDto)` |
| `UsuarioRespuesta(UsuarioBase)` | lo que se devuelve, sin password | entidad con `@Exclude()` |

La **herencia** (`class UsuarioCrear(UsuarioBase)`) copia todos los campos del padre, como `extends` en TypeScript.

⚠️ Pydantic **no tiene `PartialType`**: el esquema de actualizar se escribe a mano con `| None = None`.

### `response_model` → filtrar lo que sale

```python
@app.post("/usuarios", response_model=UsuarioRespuesta)
def crear(usuario: UsuarioCrear):
    return usuario_con_password   # devuelves TODO...
                                  # ...pero la respuesta sale SIN password
```

FastAPI **quita solo** los campos que no están en `UsuarioRespuesta`. Es como `@Exclude()` + `ClassSerializerInterceptor` en Nest, pero sin configurar nada.

---

## 4. Validadores custom

### `@field_validator` → un campo

```python
@field_validator("password")
@classmethod
def password_con_numero(cls, valor):
    if not any(c.isdigit() for c in valor):
        raise ValueError("necesita al menos un número")
    return valor          # ⚠️ siempre hay que devolver el valor
```

También sirve para **transformar** datos:
```python
@field_validator("nombre")
@classmethod
def limpiar(cls, valor):
    return valor.strip().title()    # "  ana  " → "Ana"
```

### `@model_validator` → reglas entre varios campos

```python
@model_validator(mode="after")      # después de validar todos los campos
def al_menos_un_producto(self):
    if not self.productos:
        raise ValueError("el pedido necesita al menos un producto")
    return self
```

Ejemplos típicos: "`password` y `confirmar_password` iguales", "`fecha_fin` después de `fecha_inicio`".

---

## 5. Esquemas anidados y listas

```python
class Direccion(BaseModel):
    calle: str
    ciudad: str

class Pedido(BaseModel):
    direccion: Direccion           # esquema dentro de otro
    productos: list[Producto]      # lista de esquemas
```

Le pasas **dicts** y pydantic los convierte en objetos solo:
```python
pedido = Pedido(direccion={"calle": "Mayor 1", "ciudad": "Madrid"}, ...)
pedido.direccion.ciudad   # "Madrid"
```

En Nest necesitas `@ValidateNested()` + `@Type(() => Direccion)`. Aquí basta con poner el tipo.

---

## 6. Convertir: dict ↔ objeto ↔ JSON

| Método | Qué hace | En Nest / JS |
|---|---|---|
| `Producto(nombre=..., precio=...)` | crea y valida | `new` + `validate()` |
| `Producto.model_validate(dict)` | dict → objeto (valida) | `plainToInstance()` |
| `obj.model_dump()` | objeto → dict | `instanceToPlain()` |
| `obj.model_dump_json()` | objeto → texto JSON | `JSON.stringify()` |
| `obj.model_dump(exclude_unset=True)` | solo los campos que **se mandaron** | — |

### `exclude_unset=True` → clave para el PATCH

```python
# Llega: {"edad": 30}
cambios.model_dump()                    # {"nombre": None, "edad": 30}  ❌ pisaría el nombre
cambios.model_dump(exclude_unset=True)  # {"edad": 30}                  ✅
```

---

## 7. Cuando algo falla

**Sin FastAPI**, salta un `ValidationError`:
```python
try:
    Usuario(nombre="A", email="x", edad=15)
except ValidationError as e:
    for err in e.errors():
        print(err["loc"], err["msg"])
```

**En FastAPI**, se responde **422** automáticamente, con **todos** los errores juntos:
```json
{"detail": [
  {"loc": ["body", "nombre"], "msg": "String should have at least 2 characters"},
  {"loc": ["body", "edad"],   "msg": "Input should be greater than or equal to 18"}
]}
```
(En Nest es 400 con `ValidationPipe`; en FastAPI es **422**.)

---

## Chuleta final

```
class X(BaseModel): campo: tipo         → esquema
campo: tipo = valor                     → opcional con valor por defecto
campo: tipo | None = None               → opcional, puede ser None
Field(min_length=, max_length=, ge=, le=) → reglas
EmailStr / Enum                         → email / valores fijos
class Hijo(Padre)                       → herencia (≈ extends)
@field_validator("campo")               → validar/transformar un campo
@model_validator(mode="after")          → reglas entre varios campos
X.model_validate(dict)                  → dict → objeto
obj.model_dump() / model_dump_json()    → objeto → dict / JSON
model_dump(exclude_unset=True)          → solo lo que se mandó (PATCH)
response_model=X                        → filtra la respuesta en FastAPI
```
