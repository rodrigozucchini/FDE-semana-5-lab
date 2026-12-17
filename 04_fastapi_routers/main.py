"""
FASTAPI: ROUTERS - Guía simple
==============================

¿Qué es un router?
------------------
Un router (APIRouter) es un GRUPO de rutas (endpoints) relacionadas.

Sin routers, todas las rutas van en un solo 'app' gigante:
    /usuarios, /usuarios/1, /productos, /productos/1, /pedidos ...

Con routers las separas por tema:
    router_usuarios  -> todo lo de /usuarios
    router_productos -> todo lo de /productos

Y al final los "enchufas" a la app con app.include_router().

Aquí está todo en un archivo para que sea simple. En un proyecto real,
cada router va en su propio archivo (mira RESUMEN.md).

Instalar:  pip install "fastapi[standard]"
Ejecutar:  fastapi dev main.py
Probar:    abre http://127.0.0.1:8000/docs  (documentación automática)
"""

from fastapi import APIRouter, FastAPI, HTTPException

# ---------------------------------------------------------------------------
# Datos de prueba (en un proyecto real vendrían de una base de datos)
# ---------------------------------------------------------------------------
usuarios = {1: "Ana", 2: "Luis"}
productos = {1: "Teclado", 2: "Ratón"}


# ---------------------------------------------------------------------------
# ROUTER 1: usuarios
# ---------------------------------------------------------------------------
# prefix="/usuarios" -> todas las rutas de este router empiezan con /usuarios
# tags=["Usuarios"]  -> las agrupa con ese nombre en /docs
router_usuarios = APIRouter(prefix="/usuarios", tags=["Usuarios"])


# @router.get en vez de @app.get: la ruta pertenece al router.
# "/" + prefix  ->  GET /usuarios
@router_usuarios.get("/")
def listar_usuarios():
    return usuarios


# "/{id}" + prefix  ->  GET /usuarios/1
# {id} es un parámetro de la URL; FastAPI lo convierte a int solo.
@router_usuarios.get("/{id}")
def obtener_usuario(id: int):
    if id not in usuarios:
        # HTTPException -> devuelve un error HTTP (404 = no encontrado)
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    return {"id": id, "nombre": usuarios[id]}


# POST /usuarios?nombre=Marta  -> crea un usuario
@router_usuarios.post("/")
def crear_usuario(nombre: str):
    nuevo_id = max(usuarios) + 1
    usuarios[nuevo_id] = nombre
    return {"id": nuevo_id, "nombre": nombre}


# ---------------------------------------------------------------------------
# ROUTER 2: productos
# ---------------------------------------------------------------------------
router_productos = APIRouter(prefix="/productos", tags=["Productos"])


@router_productos.get("/")          # GET /productos
def listar_productos():
    return productos


@router_productos.get("/{id}")      # GET /productos/1
def obtener_producto(id: int):
    if id not in productos:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"id": id, "nombre": productos[id]}


# ---------------------------------------------------------------------------
# LA APP: juntar todos los routers
# ---------------------------------------------------------------------------
app = FastAPI(title="Ejemplo de Routers")

# include_router "enchufa" cada router a la app.
# Sin esta línea, las rutas del router NO existen.
app.include_router(router_usuarios)
app.include_router(router_productos)


# Una ruta directa en la app (sin router) también se puede tener.
@app.get("/")
def inicio():
    return {"mensaje": "Hola! Ve a /docs para ver todas las rutas"}


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# router = APIRouter(prefix="/x", tags=["X"])  -> crea un grupo de rutas
# @router.get("/") / @router.post("/")         -> rutas del grupo
# app.include_router(router)                   -> lo enchufa a la app
#
# Rutas que quedan:
#   GET  /                -> inicio
#   GET  /usuarios        -> lista usuarios
#   GET  /usuarios/{id}   -> un usuario
#   POST /usuarios        -> crea usuario
#   GET  /productos       -> lista productos
#   GET  /productos/{id}  -> un producto
