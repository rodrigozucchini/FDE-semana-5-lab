"""
DISEÑO DE APIS: PAGINACIÓN POR CURSOR - Guía simple
===================================================

¿Qué problema resuelve?
-----------------------
Si tienes un millón de posts, no los devuelves todos juntos: los das
por partes. Hay dos formas:

OFFSET = CUÁNTOS me salto desde el principio.
    "Sáltate 20 y dame 10"  (es la típica página 1, 2, 3...)
    offset = (pagina - 1) * limite  ->  página 3 de 10 en 10: salta 20

CURSOR = un MARCAPÁGINAS que señala el último post que vi.
    "Dame 10 DESPUÉS de este post"  (no cuenta, va directo)

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

import base64
import json
import sqlite3
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel

app = FastAPI(title="Paginación por cursor")


# ===========================================================================
# Base de datos de prueba (sqlite3 viene con Python; ":memory:" = en RAM)
# ===========================================================================
db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row  # para leer las filas por nombre: fila["id"]
db.execute("CREATE TABLE posts (id INTEGER PRIMARY KEY, titulo TEXT, creado TEXT)")
# El índice es lo que hace rápido al cursor: la DB salta directo al sitio.
db.execute("CREATE INDEX idx_posts ON posts (creado DESC, id DESC)")
# 25 posts. Van de 2 en 2 con la MISMA fecha, a propósito (mira el punto 2).
db.executemany(
    "INSERT INTO posts (titulo, creado) VALUES (?, ?)",
    [(f"Post {i}", f"2026-01-{(i + 1) // 2:02d}") for i in range(1, 26)],
)


class Post(BaseModel):
    id: int
    titulo: str
    creado: str


class Pagina(BaseModel):
    items: list[Post]
    siguiente: str | None  # cursor para pedir más; None = no hay más


Limite = Annotated[int, Query(ge=1, le=100)]


# ===========================================================================
# 1) Con OFFSET: simple, pero con dos problemas
# ===========================================================================
# - Si alguien publica mientras lees, todo se corre y ves posts REPETIDOS.
# - En páginas muy altas es LENTO: la DB recorre todo lo que se salta.
@app.get("/posts-offset")
def listar_offset(pagina: Annotated[int, Query(ge=1)] = 1, limite: Limite = 10) -> list[Post]:
    filas = db.execute(
        "SELECT * FROM posts ORDER BY creado DESC, id DESC LIMIT ? OFFSET ?",
        (limite, (pagina - 1) * limite),
    ).fetchall()
    return [Post(**fila) for fila in filas]


# ===========================================================================
# 2) El cursor: guarda dónde me quedé
# ===========================================================================
# Lleva la fecha Y el id del último post. ¿Por qué los dos? Porque puede
# haber varios posts con la misma fecha, y el id desempata.
#
# Se codifica en base64 para que el cliente lo trate como un texto cualquiera
# y no lo arme a mano. OJO: NO es cifrado, no pongas datos secretos.
def crear_cursor(post: Post) -> str:
    texto = json.dumps([post.creado, post.id])
    return base64.urlsafe_b64encode(texto.encode()).decode()


def leer_cursor(cursor: str) -> tuple[str, int]:
    try:
        creado, id = json.loads(base64.urlsafe_b64decode(cursor))
        return str(creado), int(id)
    except (ValueError, TypeError):  # alguien mandó cualquier cosa
        raise HTTPException(status_code=400, detail="cursor inválido")


# ===========================================================================
# 3) Con CURSOR
# ===========================================================================
@app.get("/posts")
def listar_cursor(cursor: str | None = None, limite: Limite = 10) -> Pagina:
    # Truco: pido UNO de más. Si viene, es que hay otra página.
    if cursor is None:  # primera página
        filas = db.execute(
            "SELECT * FROM posts ORDER BY creado DESC, id DESC LIMIT ?",
            (limite + 1,),
        ).fetchall()
    else:
        creado, id = leer_cursor(cursor)
        # "<" porque el orden es DESC: los siguientes son más viejos.
        # (a, b) < (x, y) compara primero la fecha y, si empatan, el id.
        filas = db.execute(
            "SELECT * FROM posts WHERE (creado, id) < (?, ?) "
            "ORDER BY creado DESC, id DESC LIMIT ?",
            (creado, id, limite + 1),
        ).fetchall()

    hay_mas = len(filas) > limite
    items = [Post(**fila) for fila in filas[:limite]]  # quito el de más
    return Pagina(
        items=items,
        siguiente=crear_cursor(items[-1]) if hay_mas else None,
    )


# Para probar: publica un post mientras vas pasando páginas
@app.post("/posts", status_code=201)
def crear_post(titulo: str) -> Post:
    fila = db.execute(
        "INSERT INTO posts (titulo, creado) VALUES (?, '2026-12-31') RETURNING *",
        (titulo,),
    ).fetchone()
    db.commit()
    return Post(**fila)


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# GET /posts                    -> primera página + "siguiente"
# GET /posts?cursor=<siguiente> -> la página que sigue
# siguiente = null              -> se acabó
# ORDER BY creado, id           -> el id desempata
# LIMIT limite + 1              -> saber si hay más
# índice en (creado, id)        -> para que sea rápido
