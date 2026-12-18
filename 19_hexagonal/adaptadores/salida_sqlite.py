"""ADAPTADOR DE SALIDA: cumple el puerto guardando en SQLite."""

import sqlite3

from dominio.modelos import Producto


class ProductosSqlite:
    def __init__(self):
        # Base de prueba en RAM (se borra al apagar)
        self.db = sqlite3.connect(":memory:", check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute(
            "CREATE TABLE productos "
            "(id INTEGER PRIMARY KEY, nombre TEXT, precio INTEGER, stock INTEGER)"
        )
        self.db.execute("INSERT INTO productos VALUES (1, 'Teclado', 100, 20)")
        self.db.commit()

    def buscar(self, id: int) -> Producto | None:
        fila = self.db.execute(
            "SELECT * FROM productos WHERE id = ?", (id,)
        ).fetchone()
        return Producto(**fila) if fila else None

    def guardar(self, producto: Producto) -> None:
        self.db.execute(
            "UPDATE productos SET nombre = ?, precio = ?, stock = ? WHERE id = ?",
            (producto.nombre, producto.precio, producto.stock, producto.id),
        )
        self.db.commit()
