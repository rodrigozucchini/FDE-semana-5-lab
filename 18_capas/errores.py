"""Errores del negocio. No saben nada de HTTP: main.py los traduce."""


class ProductoNoEncontrado(Exception):
    pass


class SinStock(Exception):
    pass
