"""Errores del negocio. Cada entrada (API, consola) los muestra a su manera."""


class ProductoNoEncontrado(Exception):
    pass


class SinStock(Exception):
    pass
