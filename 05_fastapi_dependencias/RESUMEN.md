# Resumen: qué instala FastAPI (comparado con NestJS)

## Las dos formas de instalar

```bash
pip install fastapi                # mínimo: solo el framework
pip install "fastapi[standard]"    # recomendado: framework + servidor + extras
```

`[standard]` es un **paquete con extras**: instala FastAPI más las herramientas que casi siempre vas a necesitar.

En Nest pasa algo parecido: `nest new` te instala `@nestjs/core`, `@nestjs/common`, `@nestjs/platform-express`, etc. de golpe.

---

## Mapa rápido: cada paquete y su equivalente en Nest

### 🧱 El núcleo (vienen siempre, incluso con `pip install fastapi`)

| Paquete Python | Qué hace | Equivalente Nest / Node |
|---|---|---|
| **fastapi** | El framework: rutas, routers, validación, `/docs` | `@nestjs/core` + `@nestjs/common` |
| **starlette** | La base de FastAPI: peticiones, respuestas, middlewares. FastAPI está **construido encima** | **Express** / **Fastify** (lo que Nest usa por debajo) |
| **pydantic** | Valida y convierte datos con clases | **DTOs + `class-validator` + `class-transformer`** |
| **anyio** | Maneja lo async por dentro (sobre asyncio) | El event loop de Node (no se instala, viene incluido) |

### 🚀 Lo que añade `[standard]`

| Paquete Python | Qué hace | Equivalente Nest / Node |
|---|---|---|
| **uvicorn** | El **servidor** que ejecuta tu app y escucha en un puerto | `app.listen(3000)` (en Node el servidor HTTP viene incluido) |
| **fastapi-cli** | El comando `fastapi dev` / `fastapi run` | `@nestjs/cli` (`nest start --watch`) |
| **watchfiles** | Reinicia el servidor al guardar cambios | El `--watch` de Nest / **nodemon** |
| **uvloop** + **httptools** | Hacen a uvicorn más rápido (Linux/Mac) | Lo que haría Fastify frente a Express |
| **email-validator** | Permite `EmailStr` en pydantic | `@IsEmail()` de class-validator |
| **python-multipart** | Lee formularios y subida de archivos | **multer** (`@UseInterceptors(FileInterceptor)`) |
| **pydantic-settings** | Lee variables de entorno como una clase | **`@nestjs/config`** (`ConfigService`) |
| **python-dotenv** | Lee el archivo `.env` | **dotenv** |
| **jinja2** | Plantillas HTML (si devuelves páginas) | **Handlebars / EJS** (`@Render()`) |
| **httpx** | Cliente HTTP; lo usa `TestClient` para tests | **axios** / **supertest** |
| **websockets** | Soporte de WebSockets | `@nestjs/websockets` |

### 🔧 Dependencias de las dependencias (no las tocas)

Paquetes como `click`, `typer`, `rich` (los usa la CLI para colores y comandos), `h11`, `idna`, `certifi`, `typing_extensions`, etc.

Son como las cientos de carpetas que aparecen en `node_modules` sin que las pidas.

> 💡 La lista exacta cambia con cada versión. Para ver la tuya: `pip list`.

---

## Los 4 importantes, con ejemplo lado a lado

### 1. pydantic ↔ DTO + class-validator

**Nest**
```ts
export class CrearUsuarioDto {
  @IsString() @MinLength(2)
  nombre: string;

  @IsEmail()
  email: string;

  @IsInt() @Min(0)
  edad: number;
}
```

**FastAPI**
```python
class CrearUsuario(BaseModel):
    nombre: str = Field(min_length=2)
    email: EmailStr          # necesita email-validator
    edad: int = Field(ge=0)
```

**Diferencia clave:** en Nest tienes que activar `ValidationPipe`. En FastAPI la validación está **siempre activa**: si el JSON no cumple, responde **422** solo.

### 2. uvicorn ↔ app.listen()

**Nest**
```ts
const app = await NestFactory.create(AppModule);
await app.listen(3000);
```

**FastAPI**
```python
app = FastAPI()
uvicorn.run("main:app", port=8000, reload=True)
```

En Node el servidor HTTP **viene con el lenguaje**. Python no lo trae, por eso existe **uvicorn**.

### 3. pydantic-settings ↔ @nestjs/config

**Nest**
```ts
ConfigModule.forRoot();
configService.get('NOMBRE_APP');
```

**FastAPI**
```python
class Config(BaseSettings):
    nombre_app: str = "Mi API"   # lee la variable NOMBRE_APP

config = Config()
config.nombre_app
```

Ventaja: además **valida el tipo** (si pones `puerto: int` y en `.env` hay texto, da error).

### 4. python-multipart ↔ multer

**Nest**
```ts
@Post('login')
login(@Body('usuario') usuario: string) { ... }
```

**FastAPI**
```python
@app.post("/login")
def login(usuario: str = Form(), clave: str = Form()): ...
```

Sin `python-multipart`, `Form()` y `UploadFile` dan error.

---

## Comandos equivalentes

| Nest | FastAPI |
|---|---|
| `npm install` | `pip install -r requirements.txt` |
| `package.json` | `requirements.txt` / `pyproject.toml` |
| `node_modules/` | entorno virtual `venv/` |
| `npm run start:dev` | `fastapi dev main.py` |
| `npm run start:prod` | `fastapi run main.py` |
| Swagger con `@nestjs/swagger` (hay que configurarlo) | `/docs` **viene incluido** sin hacer nada |

---

## Estructura de un proyecto (dónde quedan las dependencias)

```
mi_api/                          (Nest equivalente)
├── venv/                        ← node_modules/
│   └── lib/python3.12/
│       └── site-packages/       ← aquí se instalan fastapi, pydantic, uvicorn...
├── requirements.txt             ← package.json (lista de dependencias)
├── .env                         ← .env
├── main.py                      ← main.ts
└── routers/                     ← modules/
    ├── __init__.py
    ├── usuarios.py
    └── productos.py
```

**`requirements.txt`**: una dependencia por línea, con su versión:
```
fastapi[standard]==0.168.1
```

**Pasos:**
```bash
python3 -m venv venv              # crea el "node_modules"
source venv/bin/activate          # lo activa (en Node no hace falta)
pip install -r requirements.txt   # ≈ npm install
```

⚠️ En Node, `node_modules` se usa solo por estar en la carpeta. En Python hay que **activar** el `venv`; si no, instalas en el Python del sistema.

### ¿Por qué `requirements.txt` queda desactualizado?

Porque **`pip` no lo modifica solo**.

- En Node: `npm install express` → actualiza `package.json` automáticamente.
- En Python: `pip install fastapi` → lo instala en el `venv`, pero **no toca** `requirements.txt`.

Hay que actualizarlo a mano:
```bash
pip freeze > requirements.txt     # apunta TODO lo instalado (incluye las internas)
```

### La opción moderna: `uv` (funciona como npm)

```bash
uv init           # ≈ npm init        → crea pyproject.toml
uv add fastapi    # ≈ npm install X   → instala + actualiza pyproject.toml + uv.lock
uv sync           # ≈ npm install     → instala todo lo del proyecto
uv run main.py    # ≈ npm run         → ejecuta dentro del venv (sin activar)
```

| Node | pip clásico | uv |
|---|---|---|
| `package.json` | `requirements.txt` | `pyproject.toml` |
| `package-lock.json` | — | `uv.lock` |
| `node_modules/` | `venv/` | `.venv/` (lo crea solo) |
| se actualiza solo | ❌ a mano | ✅ solo |

---

## Probar el ejemplo

```bash
pip install "fastapi[standard]"
python ejemplo.py
```

Abre http://127.0.0.1:8000/docs y prueba:
- `POST /usuarios` con un email malo → ves el **422** de pydantic.
- `POST /login` → formulario (python-multipart).

---

## Chuleta final

```
fastapi            → framework           (≈ @nestjs/core)
starlette          → base HTTP           (≈ Express/Fastify)
pydantic           → validación          (≈ DTO + class-validator)
uvicorn            → servidor            (≈ app.listen)
fastapi-cli        → fastapi dev/run     (≈ @nestjs/cli)
pydantic-settings  → variables de entorno (≈ @nestjs/config)
python-multipart   → formularios/archivos (≈ multer)
email-validator    → EmailStr            (≈ @IsEmail)
httpx              → cliente HTTP/tests  (≈ axios/supertest)
```
