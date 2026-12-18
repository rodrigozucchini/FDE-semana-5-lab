"""
CAPA 3: REPOSITORIO (≈ Repository)
Lo único que sabe de la base de datos. Guarda y busca, NO decide nada.
"""

import sqlite3

from esquemas import Producto

# Base de prueba en memoria (se borra al apagar)
db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row
db.execute(
    "CREATE TABLE productos "
    "(id INTEGER PRIMARY KEY, nombre TEXT, precio INTEGER, stock INTEGER)"
)
db.execute("INSERT INTO productos VALUES (1, 'Teclado', 100, 20)")
db.commit()


class ProductoRepositorio:
    def buscar(self, id: int) -> Producto | None:
        fila = db.execute("SELECT * FROM productos WHERE id = ?", (id,)).fetchone()
        # Devuelvo un Producto, no una fila: el servicio no sabe que hay SQL
        return Producto(**fila) if fila else None

    def guardar_stock(self, id: int, stock: int) -> None:
        db.execute("UPDATE productos SET stock = ? WHERE id = ?", (stock, id))
        db.commit()
