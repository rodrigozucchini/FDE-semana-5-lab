# Punto de entrada (≈ main.ts + app.module.ts en Nest)
# Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
from fastapi import FastAPI

from config import config
from routers import productos, usuarios

app = FastAPI(title=config.nombre_app)

# Enchufar los routers (≈ imports: [UsuariosModule, ProductosModule])
app.include_router(usuarios.router)
app.include_router(productos.router)


@app.get("/")
def inicio():
    return {"app": config.nombre_app}
