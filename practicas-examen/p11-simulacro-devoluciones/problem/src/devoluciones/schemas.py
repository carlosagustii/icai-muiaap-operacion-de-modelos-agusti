"""Contratos de entrada y salida del modelo (B1 y B2). Reglas en el enunciado."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class PedidoEntrada(BaseModel):
    """Datos de un pedido."""

    # TODO B1: contrato de entrada (tabla del enunciado):
    #   - rechazar campos desconocidos;
    #   - los 7 campos con su tipo y sus rangos;
    #   - `categoria` normalizada (espacios y mayusculas) antes de validarla;
    #   - regla entre campos: en la primera compra no puede haber devoluciones previas.
    #     Mensaje: "Un cliente en su primera compra no puede tener devoluciones previas".
    pass


class PrediccionSalida(BaseModel):
    """Respuesta del modelo."""

    # TODO B2: probabilidad_devolucion (0 a 1), riesgo ("bajo", "medio" o "alto")
    #   y version_modelo (texto no vacio). Sin campos extra.
    pass
