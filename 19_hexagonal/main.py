"""
ARQUITECTURA HEXAGONAL - Guía simple
====================================

¿Qué problema resuelve?
-----------------------
En la carpeta 18, el servicio importaba ProductoRepositorio (SQLite):
las reglas del negocio dependían de la base de datos.

Aquí se da vuelta: el negocio va en el CENTRO y no depende de nadie.
Dice "necesito ALGO que guarde productos" y otro se encarga del cómo.

    PUERTO     = el enchufe: qué necesito        (≈ interface)
    ADAPTADOR  = lo que se enchufa: cómo se hace (≈ class implements)

    API ─────┐                          ┌──── SQLite
             ├──→ dominio (reglas) ──→ PUERTO
    consola ─┘                          └──── memoria

REGLA: los adaptadores importan al dominio. El dominio, a nadie.

Orden para leer:
    dominio/puertos.py -> dominio/servicio.py -> adaptadores/ -> este archivo

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

from adaptadores.entrada_api import crear_app
from adaptadores.salida_sqlite import ProductosSqlite
from dominio.servicio import ProductoServicio

# Este archivo solo ENCHUFA las piezas (≈ el @Module de Nest).
# ¿Cambiar de base? Se cambia esta línea y el dominio ni se entera:
#     from adaptadores.salida_memoria import ProductosMemoria
#     repo = ProductosMemoria()
repo = ProductosSqlite()

app = crear_app(ProductoServicio(repo))
