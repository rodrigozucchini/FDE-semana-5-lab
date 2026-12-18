"""
MONOLITO MODULAR - Guía simple
==============================

¿Qué problema resuelve?
-----------------------
MONOLITO = toda la app en un solo programa. Es simple, pero si todos
importan de todos, al crecer tocas una cosa y se rompe otra.

MONOLITO MODULAR = sigue siendo UN programa, pero dividido en módulos
(productos, pedidos, avisos) con una PUERTA cada uno. Desde afuera solo
se usa la puerta, nunca lo de adentro.

    pedidos ──(llamada)──→ productos     "descuenta stock" (necesito respuesta)
    pedidos ──(evento)───→ avisos        "se creó un pedido" (no espero nada)

La puerta es el __init__.py de cada módulo (≈ exports de un @Module de Nest).

Orden para leer:
    modulos/productos/__init__.py -> modulos/pedidos/servicio.py
    -> compartido/eventos.py -> modulos/avisos/servicio.py

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

# Solo importo desde la puerta de cada módulo
from modulos import avisos, pedidos, productos

app = FastAPI(title="Monolito modular")

# ≈ @Module({ imports: [ProductosModule, PedidosModule, AvisosModule] })
app.include_router(productos.router)
app.include_router(pedidos.router)
avisos.iniciar()  # no tiene rutas: solo escucha eventos


@app.exception_handler(productos.ProductoNoEncontrado)
def manejar_no_encontrado(request: Request, exc: productos.ProductoNoEncontrado):
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(productos.SinStock)
def manejar_sin_stock(request: Request, exc: productos.SinStock):
    return JSONResponse(status_code=409, content={"detail": str(exc)})
