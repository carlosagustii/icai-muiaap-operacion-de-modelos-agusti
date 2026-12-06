"""Dependencia que entrega el artefacto a las rutas (C1)."""
from typing import Annotated

from fastapi import Depends, HTTPException, status

from devoluciones.model.artefacto import Artefacto, ModeloIncompatible, cargar_artefacto

MENSAJE_MODELO_NO_DISPONIBLE = "Modelo no disponible"


def obtener_artefacto() -> Artefacto:
    """Artefacto cargado, o 503 si no se puede cargar."""
    # TODO C1: si el artefacto no esta disponible (no existe o es incompatible),
    #   responde 503 con {"detail": "Modelo no disponible"} sin filtrar detalles internos.
    raise NotImplementedError("TODO C1: obtener_artefacto")


# (HECHO) Tipo para pedir el artefacto en una ruta: def ruta(artefacto: ArtefactoDep)
ArtefactoDep = Annotated[Artefacto, Depends(obtener_artefacto)]
