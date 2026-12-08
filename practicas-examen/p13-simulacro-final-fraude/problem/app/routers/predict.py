"""POST /predict y GET /modelo (D4)."""
from fastapi import APIRouter, Depends

from app.dependencies import ModeloDep
from app.security import verificar_api_key
from fraude.inference import predecir
from fraude.schemas import PrediccionSalida, TransaccionEntrada

# TODO D4b: router con tags=["prediccion"]; TODAS sus rutas exigen la API key.
#   POST /predict: cuerpo TransaccionEntrada, respuesta PrediccionSalida, modelo con ModeloDep.
#   GET /modelo: {"version": ..., "variables": [...], "medias": {...}} del modelo cargado.
