"""Bloque B - Carga del modelo e inferencia (NO MODIFICAR)."""
import joblib
import pytest

from conftest import MEDIAS_TEST, modelo_falso
from patinetes import inference
from patinetes.config import VERSION_MODELO
from patinetes.data.preprocesado import VARIABLES
from patinetes.model import cargador
from patinetes.schemas import PatineteEntrada, PrediccionSalida

PATINETE_CASCADO = {
    "km_recorridos": 19500.0,
    "edad_meses": 58,
    "viajes_ultima_semana": 480,
    "bateria_pct": 22.0,
    "temperatura_c": 38.0,
    "zona": "costa",
}

# --- B2: cargar_modelo --------------------------------------------------------------------


def test_b2_carga_el_modelo_de_disco(modelo_en_disco):
    cargado = cargador.cargar_modelo()
    assert isinstance(cargado, cargador.ModeloCargado)
    assert hasattr(cargado.modelo, "predict_proba")
    assert cargado.version == VERSION_MODELO
    assert set(cargado.medias) == {"bateria_pct", "temperatura_c"}


def test_b2_se_carga_una_sola_vez(modelo_en_disco):
    assert cargador.cargar_modelo() is cargador.cargar_modelo()


def test_b2_fichero_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError, match="entrenar"):
        cargador.cargar_modelo(tmp_path / "no_existe.joblib")


@pytest.mark.parametrize(
    "payload",
    [
        ["no", "es", "un", "dict"],
        {"modelo": object(), "variables": VARIABLES, "version": "1.0.0"},
        {"modelo": object(), "variables": list(reversed(VARIABLES)), "version": "1.0.0", "medias": MEDIAS_TEST},
    ],
    ids=["no_es_dict", "faltan_medias", "variables_distintas"],
)
def test_b2_payload_incompatible(tmp_path, payload):
    ruta = tmp_path / "modelo.joblib"
    joblib.dump(payload, ruta)
    with pytest.raises(cargador.ModeloIncompatible):
        cargador.cargar_modelo(ruta)


def test_b2_modelo_incompatible_es_value_error():
    assert issubclass(cargador.ModeloIncompatible, ValueError)


# --- B3: inferencia -------------------------------------------------------------------------


@pytest.mark.parametrize(
    "probabilidad, nivel",
    [(0.0, "ok"), (0.29, "ok"), (0.3, "revisar"), (0.69, "revisar"), (0.7, "retirar"), (1.0, "retirar")],
)
def test_b3_clasificar_nivel(probabilidad, nivel):
    assert inference.clasificar_nivel(probabilidad) == nivel


def test_b3_predecir_con_modelo_inyectado(caso_ok):
    resultado = inference.predecir(PatineteEntrada(**caso_ok), modelo_falso(0.8))
    assert isinstance(resultado, PrediccionSalida)
    assert resultado.model_dump() == {"probabilidad_averia": 0.8, "nivel": "retirar", "version_modelo": "test"}


def test_b3_redondea_a_4_decimales(caso_ok):
    resultado = inference.predecir(PatineteEntrada(**caso_ok), modelo_falso(0.123456789))
    assert resultado.probabilidad_averia == 0.1235


def test_b3_el_modelo_recibe_la_fila_preparada(caso_ok):
    modelo = modelo_falso(0.5)
    inference.predecir(PatineteEntrada(**{**caso_ok, "bateria_pct": None}), modelo)
    fila = modelo.modelo.ultima_fila
    assert list(fila.columns) == VARIABLES
    assert fila.loc[0, "bateria_pct"] == 55.5


def test_b3_predecir_con_el_modelo_real(modelo_en_disco, caso_ok):
    sano = inference.predecir(PatineteEntrada(**caso_ok))
    cascado = inference.predecir(PatineteEntrada(**PATINETE_CASCADO))
    assert sano.version_modelo == VERSION_MODELO
    assert cascado.probabilidad_averia > sano.probabilidad_averia


def test_b3_modelo_real_con_nulos(modelo_en_disco):
    entrada = PatineteEntrada(km_recorridos=800, edad_meses=3, viajes_ultima_semana=40)
    assert 0 <= inference.predecir(entrada).probabilidad_averia <= 1
