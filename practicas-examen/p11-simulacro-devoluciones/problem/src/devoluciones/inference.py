"""Inferencia: de un PedidoEntrada validado a un PrediccionSalida validado (B4)."""
from devoluciones.data.features import preparar_fila
from devoluciones.model.artefacto import Artefacto, cargar_artefacto
from devoluciones.schemas import PedidoEntrada, PrediccionSalida

UMBRAL_MEDIO = 0.3
UMBRAL_ALTO = 0.6


def clasificar_riesgo(probabilidad: float) -> str:
    """"bajo" si p < 0.3, "medio" si p < 0.6 y "alto" en el resto."""
    # TODO B4a
    raise NotImplementedError("TODO B4a: clasificar_riesgo")


def predecir(entrada: PedidoEntrada, artefacto: Artefacto | None = None) -> PrediccionSalida:
    """Probabilidad de devolucion y riesgo. Si no se pasa `artefacto`, se carga el de disco."""
    # TODO B4b: usa preparar_fila(...) y la probabilidad de la clase 1 (devolucion),
    #   redondeada a 4 decimales. La version sale del manifiesto.
    raise NotImplementedError("TODO B4b: predecir")
