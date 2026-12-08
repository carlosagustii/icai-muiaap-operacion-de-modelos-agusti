"""Carga del modelo: un joblib con el payload {"modelo", "variables", "version", "medias"} (B2)."""
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

from patinetes.config import RUTA_MODELO
from patinetes.data.preprocesado import VARIABLES

CLAVES_PAYLOAD = {"modelo", "variables", "version", "medias"}


class ModeloIncompatible(ValueError):
    """El fichero existe pero no corresponde con el codigo actual (HECHO)."""


@dataclass(frozen=True)
class ModeloCargado:
    """Modelo listo para predecir (HECHO)."""

    modelo: Any
    version: str
    medias: dict[str, float]

@lru_cache(maxsize=1)
def cargar_modelo(ruta: Path = RUTA_MODELO) -> ModeloCargado:
    """Carga el payload una sola vez y comprueba que es compatible."""
    # TODO B2:
    #   - el modelo se carga una sola vez y se reutiliza;
    #   - si el fichero no existe: FileNotFoundError que diga como generarlo ("uv run entrenar");
    #   - si el payload no es un dict con CLAVES_PAYLOAD, o sus variables no son
    #     exactamente VARIABLES: ModeloIncompatible;
    #   - devuelve ModeloCargado(modelo=..., version=..., medias=...).
    try:
        model = joblib.load(ruta)
    except FileNotFoundError:
        raise FileNotFoundError("generar el modelo con uv run entrenar")
    
    if not isinstance(model, dict) or model.keys() != CLAVES_PAYLOAD or model["variables"] != VARIABLES:
        raise ModeloIncompatible
    
    else:
        return ModeloCargado(modelo= model["modelo"], version= model["version"], medias= model["medias"])
    
