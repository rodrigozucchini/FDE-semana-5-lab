"""
ARQUITECTURA POR CAPAS - Guía simple
====================================

¿Qué problema resuelve?
-----------------------
Si en la ruta metes HTTP + reglas + SQL, todo queda mezclado: difícil de
leer, de probar y de cambiar. Con capas, cada archivo hace UNA cosa:

    router.py       habla HTTP           (≈ Controller de Nest)
       ↓
    servicio.py     reglas del negocio   (≈ Service)
       ↓
    repositorio.py  habla con la base    (≈ Repository)

REGLA: cada capa solo llama a la de ABAJO, nunca a la de arriba.

Orden para leer: router.py -> servicio.py -> repositorio.py

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from errores import ProductoNoEncontrado, SinStock
from router import router

app = FastAPI(title="Arquitectura por capas")
app.include_router(router)


# Aquí los errores del negocio se convierten en HTTP.
# (El servicio lanza SinStock sin saber que eso es un 409.)
@app.exception_handler(ProductoNoEncontrado)
def manejar_no_encontrado(request: Request, exc: ProductoNoEncontrado):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(SinStock)
def manejar_sin_stock(request: Request, exc: SinStock):
    return JSONResponse(status_code=409, content={"detail": str(exc)})
