"""POST /predict y GET /modelo (C3)."""
from fastapi import APIRouter, Depends

from app.dependencies import ArtefactoDep
from app.security import verificar_api_key
from devoluciones.inference import predecir
from devoluciones.schemas import PedidoEntrada, PrediccionSalida

# TODO C3a: todas las rutas de este router exigen la API key.
router = APIRouter(tags=["prediccion"])


# TODO C3b: POST /predict
#   - cuerpo PedidoEntrada, respuesta PrediccionSalida, artefacto con ArtefactoDep;
#   - un summary y los codigos 401 y 503 documentados en `responses`.


# TODO C3c: GET /modelo
#   - devuelve {"version_modelo": ..., "metricas": ...} leidos del manifiesto;
#   - tambien documenta 401 y 503.
