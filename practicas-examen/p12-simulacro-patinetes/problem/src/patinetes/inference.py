"""Inferencia: de un PatineteEntrada validado a un PrediccionSalida validado (B3)."""
from patinetes.data.preprocesado import preparar
from patinetes.model.cargador import ModeloCargado, cargar_modelo
from patinetes.schemas import PatineteEntrada, PrediccionSalida

UMBRAL_REVISAR = 0.3
UMBRAL_RETIRAR = 0.7


def clasificar_nivel(probabilidad: float) -> str:
    """"ok" si p < 0.3, "revisar" si p < 0.7 y "retirar" en el resto."""
    # TODO B3a
    if probabilidad<0.3:
        return "ok"
    elif probabilidad<0.7:
        return "revisar"
    else:
        return "retirar"

def predecir(entrada: PatineteEntrada, modelo: ModeloCargado | None = None) -> PrediccionSalida:
    """Probabilidad de averia y nivel. Si no se pasa `modelo`, se carga el de disco."""
    # TODO B3b: prepara la fila con preparar(...) y las medias DEL MODELO, y usa la
    #   probabilidad de la clase 1 (averia), redondeada a 4 decimales.
    if not modelo:
        modelo = cargar_modelo()
    fila = preparar(entrada, modelo.medias)
    prob = modelo.modelo.predict_proba(fila)[0][1]
    prob = round(prob, 4)
    clasificado = clasificar_nivel(prob)
    return PrediccionSalida(probabilidad_averia= prob, nivel=clasificado, version_modelo=modelo.version)

