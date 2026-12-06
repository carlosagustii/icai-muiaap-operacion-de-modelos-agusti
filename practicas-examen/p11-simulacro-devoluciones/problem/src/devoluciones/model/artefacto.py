"""Artefacto del modelo: carpeta con model.joblib + manifest.json (B3)."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from devoluciones.config import FICHERO_MANIFIESTO, FICHERO_MODELO, RUTA_ARTEFACTO
from devoluciones.data.features import VARIABLES


class ModeloIncompatible(ValueError):
    """El artefacto existe pero no corresponde con el codigo actual (HECHO)."""


class Manifiesto(BaseModel):
    """Lo que describe al modelo: se valida ANTES de cargarlo."""

    # TODO B3a: los 4 campos de manifest.json (tabla del enunciado), sin campos extra.
    pass


@dataclass(frozen=True)
class Artefacto:
    """Modelo listo para predecir y su manifiesto (HECHO)."""

    modelo: Any
    manifiesto: Manifiesto


def cargar_artefacto(carpeta: Path = RUTA_ARTEFACTO) -> Artefacto:
    """Valida el manifiesto, comprueba las variables y despues carga el modelo (una sola vez)."""
    # TODO B3b:
    #   - se carga una sola vez y se reutiliza;
    #   - si falta manifest.json o model.joblib: FileNotFoundError que diga como
    #     generarlo ("uv run entrenar");
    #   - manifiesto que no valida, o variables distintas de VARIABLES: ModeloIncompatible;
    #   - el manifiesto se comprueba ANTES de abrir model.joblib;
    #   - devuelve Artefacto(modelo=..., manifiesto=...).
    raise NotImplementedError("TODO B3b: cargar_artefacto")
