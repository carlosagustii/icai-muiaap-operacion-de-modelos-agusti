"""Preprocesado: de cualquier entrada a un DataFrame listo para el modelo (B1)."""
import pandas as pd
from pydantic import BaseModel

# (HECHO) Variables del modelo, en el orden exacto con el que se entreno
NUMERICAS = ["km_recorridos", "edad_meses", "viajes_ultima_semana", "bateria_pct", "temperatura_c"]
CATEGORICAS = ["zona"]
VARIABLES = NUMERICAS + CATEGORICAS
# (HECHO) Columnas que pueden venir vacias y con que se rellenan
OPCIONALES = ["bateria_pct", "temperatura_c"]  # con la MEDIA DEL ENTRENAMIENTO
ZONA_DESCONOCIDA = "desconocida"  # para zona vacia


def a_dataframe(datos) -> pd.DataFrame:
    """dict, lista de dicts, DataFrame o modelo Pydantic -> DataFrame (una fila por patinete)."""
    # TODO B1a: acepta un modelo Pydantic, un dict, una lista (de dicts o de modelos
    #   Pydantic) o un DataFrame (devuelve una COPIA). Cualquier otra cosa: TypeError.
    if isinstance(datos, pd.DataFrame):
        return datos.copy()
    if isinstance(datos, BaseModel):
        datos = datos.model_dump()
    if isinstance(datos, dict):
        return pd.DataFrame([datos])
    if isinstance(datos, list):
        filas = [d.model_dump() if isinstance(d, BaseModel) else d for d in datos]
        return pd.DataFrame(filas)
    raise TypeError(f"Entrada no soportada: {type(datos).__name__}")  # este no he sabido hacerlo, no lo habia visto nunca asi, corrigeme si no es asi


def preparar(datos, medias: dict[str, float]) -> pd.DataFrame:
    """Convierte a DataFrame, comprueba columnas, rellena nulos y ordena como VARIABLES."""
    # TODO B1b:
    #   - usa a_dataframe();
    #   - si falta alguna columna de VARIABLES: ValueError que diga cuales;
    #   - quedate solo con VARIABLES y en ese orden;
    #   - OPCIONALES vacias -> la media de `medias` (la del entrenamiento, no la del lote);
    #   - zona vacia -> ZONA_DESCONOCIDA;
    #   - no modifiques el DataFrame que te pasen.
    df = a_dataframe(datos)
    claves = list(df.keys())
    faltan = []
    for i in list(df.keys()):
        if i != VARIABLES[claves.index(i)]:
            faltan += i
    if faltan != []:
        raise ValueError(f"faltan las variables {faltan}")
    elif claves != VARIABLES:
        raise ValueError("las variables no estan en orden o sobra alguna") 
    elif df["bateria_pct"] is None:
        df["bateria_pct"] 
    
