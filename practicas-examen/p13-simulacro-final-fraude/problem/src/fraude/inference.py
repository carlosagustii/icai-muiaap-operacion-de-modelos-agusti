"""Inferencia: de un TransaccionEntrada validado a un PrediccionSalida validado (C3)."""
from fraude.data.preprocesado import preparar
from fraude.model.cargador import ModeloCargado, cargar_modelo
from fraude.schemas import PrediccionSalida, TransaccionEntrada

UMBRAL_VERIFICAR = 0.4
UMBRAL_BLOQUEAR = 0.8


def decidir(probabilidad: float) -> str:
    """"aceptar" si p < 0.4, "verificar" si p < 0.8 y "bloquear" en el resto."""
    # TODO C3a
    raise NotImplementedError("TODO C3a: decidir")


def predecir(entrada: TransaccionEntrada, modelo: ModeloCargado | None = None) -> PrediccionSalida:
    """Probabilidad de fraude y decision. Si no se pasa `modelo`, se carga el de disco."""
    # TODO C3b: preparar() con las medias DEL MODELO; probabilidad de la clase 1 (fraude),
    #   redondeada a 4 decimales.
    raise NotImplementedError("TODO C3b: predecir")
