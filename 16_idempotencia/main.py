"""
DISEÑO DE APIS: IDEMPOTENCIA - Guía simple
==========================================

¿Qué problema resuelve?
-----------------------
El cliente paga, se corta internet y no le llega la respuesta.
¿Se cobró o no? No lo sabe, así que reintenta... y se cobra DOS VECES.

IDEMPOTENTE = hacerlo 1 vez o 5 veces deja el mismo resultado.
    Botón de "piso 3" del ascensor: aunque lo aprietes 5 veces, vas al 3.

Solución: el cliente manda una clave única por cada pago.
    Idempotency-Key: abc-123
Si el servidor ya vio esa clave, NO cobra: devuelve la respuesta guardada.

En Nest: se suele hacer con un Interceptor (no viene incluido).

Ejecutar:  fastapi dev main.py   ->  http://127.0.0.1:8000/docs
"""

import time
from threading import Lock
from typing import Annotated

from fastapi import FastAPI, Header, HTTPException, Response
from pydantic import BaseModel, Field

app = FastAPI(title="Idempotencia")


class PagoNuevo(BaseModel):
    cliente: str
    monto: int = Field(gt=0)


class Pago(PagoNuevo):
    id: int


pagos: list[Pago] = []


# ===========================================================================
# La lógica de cobrar (no sabe nada de idempotencia)
# ===========================================================================
def cobrar(datos: PagoNuevo) -> Pago:
    time.sleep(2)  # simula que el banco tarda
    if datos.monto > 1000:
        raise HTTPException(status_code=402, detail="Tarjeta rechazada")
    pago = Pago(id=len(pagos) + 1, **datos.model_dump())
    pagos.append(pago)
    return pago


# ===========================================================================
# 1) SIN idempotencia: si reintentas, cobra otra vez
# ===========================================================================
@app.post("/pagos-inseguro", status_code=201)
def pagar_inseguro(datos: PagoNuevo) -> Pago:
    return cobrar(datos)


# ===========================================================================
# 2) CON idempotencia
# ===========================================================================
# Por cada clave guardo qué me pidieron y qué respondí.
class Registro(BaseModel):
    datos: PagoNuevo
    respuesta: Pago | None = None  # None = todavía se está cobrando


# En memoria para que sea simple. En una app real: Redis o la base de datos.
registros: dict[str, Registro] = {}
candado = Lock()  # para que dos peticiones a la vez no pasen las dos


@app.post("/pagos", status_code=201)
def pagar(
    datos: PagoNuevo,
    response: Response,
    # FastAPI lo lee del header "Idempotency-Key". Si falta, responde 422.
    idempotency_key: Annotated[str, Header(min_length=1, max_length=100)],
) -> Pago:
    # Paso 1: miro la clave y, si es nueva, la reservo ANTES de cobrar.
    with candado:
        registro = registros.get(idempotency_key)
        if registro is None:
            registros[idempotency_key] = Registro(datos=datos)

    # Paso 2: la clave ya existía -> NO se cobra
    if registro is not None:
        if registro.datos != datos:
            raise HTTPException(422, "Esa clave ya se usó con otros datos")
        if registro.respuesta is None:
            raise HTTPException(409, "Ese pago todavía se está procesando")
        response.headers["Idempotent-Replayed"] = "true"  # aviso: es repetida
        return registro.respuesta

    # Paso 3: la clave es nueva -> cobro y guardo la respuesta
    try:
        pago = cobrar(datos)
    except HTTPException:
        # Seguro que NO se cobró: libero la clave para que pueda reintentar.
        # Con otros errores no la libero, porque no sé si se cobró.
        del registros[idempotency_key]
        raise
    registros[idempotency_key].respuesta = pago
    return pago


# Para probar: mira cuántas veces se cobró de verdad
@app.get("/pagos")
def listar_pagos() -> list[Pago]:
    return pagos


# ---------------------------------------------------------------------------
# RESUMEN RÁPIDO
# ---------------------------------------------------------------------------
# Idempotency-Key                  -> la crea el cliente, una por pago
# clave nueva                      -> cobra y guarda la respuesta
# misma clave, mismos datos        -> devuelve la guardada, no cobra
# misma clave, otros datos         -> 422
# misma clave, aún en proceso      -> 409
