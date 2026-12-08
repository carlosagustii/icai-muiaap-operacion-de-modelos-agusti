"""Dependencia que entrega el modelo a las rutas (C2)."""
from typing import Annotated

from fastapi import Depends, HTTPException, status

from patinetes.model.cargador import ModeloCargado, ModeloIncompatible, cargar_modelo

MENSAJE_MODELO_NO_DISPONIBLE = "Modelo no disponible"


def obtener_modelo() -> ModeloCargado:
    """Modelo cargado, o 503 si no se puede cargar."""
    # TODO C2: si el modelo no esta disponible (no existe o es incompatible), responde
    #   503 con {"detail": "Modelo no disponible"} sin filtrar detalles internos.
    try:
        modelo = cargar_modelo()
    except (FileNotFoundError, TypeError, ModeloIncompatible):
        raise HTTPException(status_code=503, detail="Modelo no disponible")
    return modelo


# (HECHO) Tipo para pedir el modelo en una ruta: def ruta(modelo: ModeloDep)
ModeloDep = Annotated[ModeloCargado, Depends(obtener_modelo)]
