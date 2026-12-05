"""POST /predict: riesgo de retraso de un envio (C3)."""
from fastapi import APIRouter, Depends

from app.dependencies import ModeloDep
from app.security import verificar_api_key
from envios.inference import predecir
from envios.schemas import EnvioEntrada, PrediccionSalida

# TODO C3a: todas las rutas de este router exigen la API key.
router = APIRouter(tags=["prediccion"], dependencies= [Depends(verificar_api_key)]) #PONER AQUI EL VERIFICAR APIKEY PARA QUE SIEMPRE SE EJECUTE



# TODO C3b: POST /predict
#   - cuerpo EnvioEntrada, respuesta PrediccionSalida, modelo con ModeloDep;
#   - documenta en `responses` los codigos 401 y 503.
@router.post("/predict", 
             summary="Predice el riesgo de retraso de un envio", 
             response_model=PrediccionSalida, 
             responses = {200: {"description": "Prediccion de riesgo de retraso"},
                        401: {"description": "API key incorrecta o ausente"}, 
                        503: {"description": "Modelo no disponible"}})              #INTENTAR MANTENER ESTA ESTRUCTURA
def predecir_retraso(entrada:EnvioEntrada, modelo:ModeloDep) -> PrediccionSalida:
    """ Predice el riesgo de retraso de un envio.
    - 401 si no hay API key o es incorrecta.
    - 503 si el modelo no esta disponible.  """

    return predecir(entrada, modelo)