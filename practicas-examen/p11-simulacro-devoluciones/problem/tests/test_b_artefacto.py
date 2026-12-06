"""Bloque B - Artefacto con manifiesto e inferencia (NO MODIFICAR)."""
import json

import joblib
import pytest
from pydantic import ValidationError

from conftest import artefacto_falso
from devoluciones import inference
from devoluciones.config import VERSION_MODELO
from devoluciones.data.features import VARIABLES
from devoluciones.model import artefacto as art
from devoluciones.schemas import PedidoEntrada, PrediccionSalida

MANIFIESTO_OK = {
    "version_modelo": "1.0.0",
    "variables": VARIABLES,
    "version_sklearn": "1.7.2",
    "metricas": {"f1": 0.71},
}

PEDIDO_ARRIESGADO = {
    "precio_eur": 1900.0,
    "categoria": "ropa",
    "dias_entrega": 28,
    "talla_distinta": True,
    "devoluciones_previas": 45,
    "valoracion_producto": 1.2,
    "es_primera_compra": False,
}


def escribir_artefacto(carpeta, manifiesto=MANIFIESTO_OK, modelo="un-modelo"):
    carpeta.mkdir(parents=True, exist_ok=True)
    texto = manifiesto if isinstance(manifiesto, str) else json.dumps(manifiesto)
    (carpeta / "manifest.json").write_text(texto, encoding="utf-8")
    if modelo is not None:
        joblib.dump(modelo, carpeta / "model.joblib")
    return carpeta


# --- B3a: Manifiesto --------------------------------------------------------------------


def test_b3_manifiesto_valido():
    manifiesto = art.Manifiesto(**MANIFIESTO_OK)
    assert manifiesto.variables == VARIABLES
    assert manifiesto.metricas["f1"] == 0.71


@pytest.mark.parametrize(
    "cambio",
    [{"extra": "x"}, {"version_modelo": ""}, {"variables": []}, {"metricas": {"f1": "alto"}}],
    ids=["campo_extra", "version_vacia", "sin_variables", "metrica_no_numerica"],
)
def test_b3_manifiesto_invalido(cambio):
    with pytest.raises(ValidationError):
        art.Manifiesto(**{**MANIFIESTO_OK, **cambio})


def test_b3_manifiesto_falta_campo():
    datos = dict(MANIFIESTO_OK)
    del datos["version_sklearn"]
    with pytest.raises(ValidationError):
        art.Manifiesto(**datos)


# --- B3b: cargar_artefacto -----------------------------------------------------------------


def test_b3_carga_el_artefacto_de_disco(artefacto_en_disco):
    cargado = art.cargar_artefacto()
    assert isinstance(cargado, art.Artefacto)
    assert hasattr(cargado.modelo, "predict_proba")
    assert cargado.manifiesto.version_modelo == VERSION_MODELO


def test_b3_se_carga_una_sola_vez(artefacto_en_disco):
    assert art.cargar_artefacto() is art.cargar_artefacto()


def test_b3_carpeta_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError, match="entrenar"):
        art.cargar_artefacto(tmp_path / "no_existe")


def test_b3_falta_el_modelo(tmp_path):
    carpeta = escribir_artefacto(tmp_path / "a", modelo=None)
    with pytest.raises(FileNotFoundError, match="entrenar"):
        art.cargar_artefacto(carpeta)


@pytest.mark.parametrize(
    "manifiesto",
    ["esto no es json", {"version_modelo": "1.0.0"}, {**MANIFIESTO_OK, "variables": list(reversed(VARIABLES))}],
    ids=["json_roto", "incompleto", "variables_en_otro_orden"],
)
def test_b3_manifiesto_incompatible(tmp_path, manifiesto):
    carpeta = escribir_artefacto(tmp_path / "a", manifiesto=manifiesto)
    with pytest.raises(art.ModeloIncompatible):
        art.cargar_artefacto(carpeta)


def test_b3_valida_el_manifiesto_antes_de_cargar_el_modelo(tmp_path):
    """Si el manifiesto no cuadra, model.joblib ni se abre (aqui ni siquiera es un joblib)."""
    carpeta = escribir_artefacto(tmp_path / "a", manifiesto={**MANIFIESTO_OK, "variables": ["otra"]}, modelo=None)
    (carpeta / "model.joblib").write_bytes(b"esto no es un joblib")
    with pytest.raises(art.ModeloIncompatible):
        art.cargar_artefacto(carpeta)


def test_b3_modelo_incompatible_es_value_error():
    assert issubclass(art.ModeloIncompatible, ValueError)


# --- B4: inferencia -------------------------------------------------------------------------


@pytest.mark.parametrize(
    "probabilidad, riesgo",
    [(0.0, "bajo"), (0.29, "bajo"), (0.3, "medio"), (0.59, "medio"), (0.6, "alto"), (1.0, "alto")],
)
def test_b4_clasificar_riesgo(probabilidad, riesgo):
    assert inference.clasificar_riesgo(probabilidad) == riesgo


def test_b4_predecir_con_artefacto_inyectado(caso_ok):
    resultado = inference.predecir(PedidoEntrada(**caso_ok), artefacto_falso(0.8))
    assert isinstance(resultado, PrediccionSalida)
    assert resultado.model_dump() == {
        "probabilidad_devolucion": 0.8,
        "riesgo": "alto",
        "version_modelo": "test",
    }


def test_b4_redondea_a_4_decimales(caso_ok):
    resultado = inference.predecir(PedidoEntrada(**caso_ok), artefacto_falso(0.123456789))
    assert resultado.probabilidad_devolucion == 0.1235


def test_b4_predecir_con_el_modelo_real(artefacto_en_disco, caso_ok):
    seguro = inference.predecir(PedidoEntrada(**caso_ok))
    arriesgado = inference.predecir(PedidoEntrada(**PEDIDO_ARRIESGADO))
    assert seguro.version_modelo == VERSION_MODELO
    assert arriesgado.probabilidad_devolucion > seguro.probabilidad_devolucion
