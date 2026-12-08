"""Preprocesado: de la entrada a un DataFrame listo para el modelo (C1)."""
import pandas as pd
from pydantic import BaseModel

# (HECHO) Variables del modelo, en el orden exacto con el que se entreno
NUMERICAS = [
    "importe_eur",
    "hora",
    "es_cliente_nuevo",
    "intentos_fallidos_24h",
    "distancia_km_habitual",
    "antiguedad_tarjeta_meses",
]
CATEGORICAS = ["pais", "canal"]
VARIABLES = NUMERICAS + CATEGORICAS
# (HECHO) Que se hace con los vacios
CON_MEDIA = ["distancia_km_habitual", "antiguedad_tarjeta_meses"]  # media DEL ENTRENAMIENTO
CON_VALOR = {"intentos_fallidos_24h": 0}  # un valor fijo


def preparar(datos, medias: dict[str, float]) -> pd.DataFrame:
    """dict, lista de dicts, DataFrame o modelo Pydantic -> DataFrame listo para el modelo."""
    # TODO C1 (detalle en el enunciado):
    #   - cualquiera de los 4 tipos de entrada -> DataFrame (otro tipo: TypeError);
    #   - si falta alguna columna de VARIABLES: ValueError que diga cuales;
    #   - solo VARIABLES y en ese orden;
    #   - vacios: CON_MEDIA con `medias`, CON_VALOR con su valor;
    #   - sin modificar el DataFrame que te pasen.
    raise NotImplementedError("TODO C1: preparar")
