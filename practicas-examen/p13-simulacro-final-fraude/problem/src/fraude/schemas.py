"""Contratos de entrada y salida del modelo (B). Reglas en el enunciado."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MAX_MESES_CLIENTE_NUEVO = 12


class TransaccionEntrada(BaseModel):
    """Datos de un pago con tarjeta."""

    # TODO B1: contrato de entrada (tabla del enunciado):
    #   - rechazar campos desconocidos;
    #   - los 8 campos con su tipo y sus rangos (3 de ellos pueden venir vacios);
    #   - `pais` normalizado a MAYUSCULAS y `canal` a minusculas, quitando espacios;
    #   - regla entre campos (ojo: la antiguedad puede venir vacia).
    pass


class PrediccionSalida(BaseModel):
    """Respuesta del modelo."""

    # TODO B2: probabilidad_fraude (0 a 1), decision ("aceptar", "verificar" o
    #   "bloquear") y version_modelo (texto no vacio). Sin campos extra.
    pass
