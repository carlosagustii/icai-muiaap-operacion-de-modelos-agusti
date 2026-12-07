"""POST /predict (C4b)."""
from fastapi import APIRouter, Depends

from app.dependencies import ModeloDep
from app.security import verificar_api_key
from patinetes.inference import predecir
from patinetes.schemas import PatineteEntrada, PrediccionSalida

# TODO C4b: router con tags=["prediccion"]; TODAS sus rutas exigen la API key.
#   POST /predict: cuerpo PatineteEntrada, respuesta PrediccionSalida, modelo con ModeloDep.
