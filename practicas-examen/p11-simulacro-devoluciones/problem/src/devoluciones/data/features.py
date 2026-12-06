"""Variables del modelo y preparacion de la fila (HECHO)."""
import pandas as pd

NUMERICAS = [
    "precio_eur",
    "dias_entrega",
    "devoluciones_previas",
    "valoracion_producto",
    "talla_distinta",
    "es_primera_compra",
]
CATEGORICAS = ["categoria"]
# Orden exacto de columnas con el que se entreno el modelo
VARIABLES = NUMERICAS + CATEGORICAS


def preparar_fila(datos: dict) -> pd.DataFrame:
    """DataFrame de una fila con las columnas en el orden de VARIABLES."""
    return pd.DataFrame([[datos[v] for v in VARIABLES]], columns=VARIABLES)
