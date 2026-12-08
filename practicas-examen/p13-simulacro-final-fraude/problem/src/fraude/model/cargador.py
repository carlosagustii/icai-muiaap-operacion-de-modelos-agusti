"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version", "medias"} (C2)."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from fraude.config import RUTA_MODELO
from fraude.data.preprocesado import VARIABLES

CLAVES_PAYLOAD = {"modelo", "variables", "version", "medias"}


class ModeloIncompatible(ValueError):
    """El fichero existe pero no corresponde con el codigo actual (HECHO)."""


@dataclass(frozen=True)
class ModeloCargado:
    """Modelo listo para predecir (HECHO)."""

    modelo: Any
    version: str
    variables: list[str]
    medias: dict[str, float]


def cargar_modelo(ruta: Path = RUTA_MODELO) -> ModeloCargado:
    """Carga el payload una sola vez y comprueba que es compatible."""
    # TODO C2:
    #   - una sola vez;
    #   - no existe -> FileNotFoundError que diga como generarlo ("uv run entrenar");
    #   - no es un dict con CLAVES_PAYLOAD, o variables != VARIABLES -> ModeloIncompatible;
    #   - devuelve ModeloCargado(...) con sus 4 datos.
    raise NotImplementedError("TODO C2: cargar_modelo")
