"""
FASTAPI: Depends (inyección de dependencias) - Guía simple
==========================================================

¿Qué es Depends?
----------------
Depends le dice a FastAPI: "antes de ejecutar esta ruta, ejecuta ESTO
y pásame el resultado".

Es el equivalente a los PROVIDERS de Nest, pero sin módulos,
sin @Injectable y sin registrar nada: cualquier función o clase sirve.

Nest:     constructor(private service: UsuariosService) {}
FastAPI:  def ruta(service: UsuariosService = Depends()):

Instalar:  pip install "fastapi[standard]"
Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

from fastapi import APIRouter, Depends, FastAPI, Header, HTTPException

app = FastAPI(title="Ejemplo de Depends")


# ===========================================================================
# 1) Dependencia con una FUNCIÓN: parámetros comunes
# ===========================================================================
# Muchas rutas necesitan paginación (?pagina=1&limite=10).
# En vez de repetir los parámetros en cada ruta, los pones en una función.
def paginacion(pagina: int = 1, limite: int = 10) -> dict:
    return {"pagina": pagina, "limite": limite}


@app.get("/articulos")
def listar_articulos(pag: dict = Depends(paginacion)):
    # FastAPI llamó a paginacion() con los ?pagina y ?limite de la URL
    # y nos pasa el resultado en 'pag'.
    return {"articulos": ["a", "b"], "paginacion": pag}


# ===========================================================================
# 2) Un SERVICE con una CLASE (≈ @Injectable() de Nest)
# ===========================================================================
# Una clase normal. No hace falta decorador ni registrarla en ningún módulo.
class UsuariosService:
    def __init__(self):
        print("  -> UsuariosService creado")  # para ver cuándo se crea

    def listar(self) -> list[str]:
        return ["Ana", "Luis"]


# Depends() vacío: FastAPI usa el TIPO (UsuariosService) y hace
# UsuariosService() por ti.
# OJO: se crea UNO NUEVO en cada petición (en Nest es singleton por defecto).
@app.get("/usuarios")
def listar_usuarios(service: UsuariosService = Depends()):
    return service.listar()


# ===========================================================================
# 3) SINGLETON: una sola instancia para toda la app (≈ default de Nest)
# ===========================================================================
class ContadorService:
    def __init__(self):
        self.visitas = 0


# Se crea UNA vez al arrancar la app...
contador = ContadorService()


# ...y la función siempre devuelve esa misma instancia.
def get_contador() -> ContadorService:
    return contador


@app.get("/visitas")
def visitas(c: ContadorService = Depends(get_contador)):
    c.visitas += 1  # se acumula entre peticiones porque es la misma
    return {"visitas": c.visitas}


# ===========================================================================
# 4) Dependencias ANIDADAS: un service que usa otro (≈ inyectar en constructor)
# ===========================================================================
# Nest:
#   @Injectable() class ProductosRepo {}
#   @Injectable() class ProductosService {
#     constructor(private repo: ProductosRepo) {}
#   }
class ProductosRepo:
    def buscar_todos(self) -> list[str]:
        return ["Teclado", "Ratón"]  # aquí iría la base de datos


class ProductosService:
    # El service pide el repo con Depends en su __init__.
    # FastAPI crea primero el repo y luego el service, solo.
    def __init__(self, repo: ProductosRepo = Depends()):
        self.repo = repo

    def listar(self) -> list[str]:
        return self.repo.buscar_todos()


@app.get("/productos")
def listar_productos(service: ProductosService = Depends()):
    return service.listar()


# ===========================================================================
# 5) AUTENTICACIÓN con Depends (≈ Guard de Nest)
# ===========================================================================
# Lee el header 'token'. Si no es válido, lanza un error y la ruta
# NUNCA se ejecuta (igual que un guard que devuelve false).
def verificar_token(token: str = Header()) -> str:
    if token != "secreto":
        raise HTTPException(status_code=401, detail="Token inválido")
    return "ana"  # devolvemos el usuario logueado


# Así recibes el usuario en la ruta (≈ @UseGuards + @Req() user)
@app.get("/perfil")
def perfil(usuario: str = Depends(verificar_token)):
    return {"usuario": usuario}


# Proteger un ROUTER ENTERO (≈ @UseGuards en el controller):
# dependencies=[...] se ejecuta en todas sus rutas.
router_admin = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(verificar_token)],
)


@router_admin.get("/panel")
def panel():
    return {"panel": "solo con token"}


app.include_router(router_admin)


# ===========================================================================
# 6) Dependencia con YIELD: abrir y cerrar recursos (ej: base de datos)
# ===========================================================================
# Lo que va ANTES del yield se ejecuta antes de la ruta.
# Lo que va DESPUÉS se ejecuta cuando la ruta terminó (aunque falle).
# Perfecto para abrir y cerrar una conexión a la base de datos.
def get_db():
    print("  -> abro conexión a la DB")
    db = {"conexion": "abierta"}  # aquí iría la conexión real
    try:
        yield db                  # se lo paso a la ruta
    finally:
        print("  -> cierro conexión a la DB")


@app.get("/datos")
def datos(db: dict = Depends(get_db)):
    return {"db": db}


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# x = Depends(funcion)        -> ejecuta la función y te pasa el resultado
# x: Clase = Depends()        -> crea Clase() en cada petición
# Depends(get_singleton)      -> función que devuelve siempre la misma instancia
# __init__(self, y = Depends()) -> dependencias anidadas
# raise HTTPException(401)    -> dentro de una dependencia = Guard
# APIRouter(dependencies=[Depends(f)]) -> aplicar a todo un router
# yield en la dependencia     -> código antes/después de la ruta (abrir/cerrar)
