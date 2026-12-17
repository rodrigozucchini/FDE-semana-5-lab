"""
FASTAPI: QUÉ HACE CADA DEPENDENCIA - Ejemplo
============================================

Este archivo usa las dependencias principales que instala
'pip install "fastapi[standard]"', y marca cuál hace cada cosa.
(Con su equivalente en NestJS al lado.)

Ejecutar:  python ejemplo.py          (usa uvicorn directamente)
     o:    fastapi dev ejemplo.py     (usa fastapi-cli)
Probar:    http://127.0.0.1:8000/docs
"""

# fastapi   -> el framework (≈ @nestjs/core + @nestjs/common)
from fastapi import FastAPI, Form

# pydantic  -> valida datos con clases (≈ DTO + class-validator)
# EmailStr  -> necesita 'email-validator' (≈ @IsEmail())
from pydantic import BaseModel, EmailStr, Field

# pydantic-settings -> lee variables de entorno / .env (≈ @nestjs/config)
from pydantic_settings import BaseSettings

# uvicorn   -> el servidor que ejecuta la app (≈ Express/Fastify debajo de Nest)
import uvicorn


# ---------------------------------------------------------------------------
# Configuración con pydantic-settings (+ python-dotenv para leer .env)
# ---------------------------------------------------------------------------
# Lee la variable de entorno NOMBRE_APP; si no existe, usa el valor por defecto.
# Nest: ConfigModule.forRoot() + configService.get('NOMBRE_APP')
class Config(BaseSettings):
    nombre_app: str = "Mi API"


config = Config()

# starlette -> está DEBAJO de FastAPI: maneja peticiones, respuestas,
# middlewares... No lo importas tú, FastAPI lo usa solo.
# (≈ Express/Fastify dentro de Nest)
app = FastAPI(title=config.nombre_app)


# ---------------------------------------------------------------------------
# Validación con pydantic (≈ DTO de Nest)
# ---------------------------------------------------------------------------
# Nest:
#   export class CrearUsuarioDto {
#     @IsString() @MinLength(2) nombre: string;
#     @IsEmail() email: string;
#     @IsInt() @Min(0) edad: number;
#   }
class CrearUsuario(BaseModel):
    nombre: str = Field(min_length=2)
    email: EmailStr               # valida que sea un email (email-validator)
    edad: int = Field(ge=0)       # ge = "mayor o igual que" 0


# Si el JSON no cumple el modelo, FastAPI responde 422 automáticamente.
# Nest: necesitas ValidationPipe; aquí viene activado por defecto.
@app.post("/usuarios")
def crear_usuario(usuario: CrearUsuario):
    return {"creado": usuario}


# ---------------------------------------------------------------------------
# Formularios con python-multipart (≈ multer en Nest)
# ---------------------------------------------------------------------------
# Form(...) lee datos de un <form> HTML en vez de JSON.
# Sin python-multipart instalado, esto da error al arrancar.
@app.post("/login")
def login(usuario: str = Form(), clave: str = Form()):
    return {"usuario": usuario}


# ---------------------------------------------------------------------------
# Arrancar el servidor con uvicorn (≈ app.listen(3000) en Nest)
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    uvicorn.run("ejemplo:app", reload=True)  # reload ≈ nest start --watch
