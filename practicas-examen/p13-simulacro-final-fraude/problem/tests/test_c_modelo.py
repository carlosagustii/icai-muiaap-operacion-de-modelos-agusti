"""Bloque C - Carga del modelo e inferencia (NO MODIFICAR)."""
import joblib
import pytest

from conftest import MEDIAS_TEST, modelo_falso
from fraude import inference
from fraude.config import VERSION_MODELO
from fraude.data.preprocesado import VARIABLES
from fraude.model import cargador
from fraude.schemas import PrediccionSalida, TransaccionEntrada

PAGO_SOSPECHOSO = {
    "importe_eur": 4800.0,
    "hora": 3,
    "pais": "OTRO",
    "canal": "web",
    "es_cliente_nuevo": True,
    "intentos_fallidos_24h": 6,
    "distancia_km_habitual": 900.0,
    "antiguedad_tarjeta_meses": 1,
}

# --- C2: cargar_modelo --------------------------------------------------------------------


def test_c2_carga_el_modelo_de_disco(modelo_en_disco):
    cargado = cargador.cargar_modelo()
    assert isinstance(cargado, cargador.ModeloCargado)
    assert hasattr(cargado.modelo, "predict_proba")
    assert cargado.version == VERSION_MODELO
    assert cargado.variables == VARIABLES
    assert set(cargado.medias) == set(MEDIAS_TEST)


def test_c2_se_carga_una_sola_vez(modelo_en_disco):
    assert cargador.cargar_modelo() is cargador.cargar_modelo()


def test_c2_fichero_inexistente(tmp_path):
    with pytest.raises(FileNotFoundError, match="entrenar"):
        cargador.cargar_modelo(tmp_path / "no_existe.joblib")


@pytest.mark.parametrize(
    "payload",
    [
        "no soy un dict",
        {"modelo": object(), "variables": VARIABLES, "version": "1"},
        {"modelo": object(), "variables": VARIABLES[:-1], "version": "1", "medias": MEDIAS_TEST},
    ],
    ids=["no_es_dict", "faltan_medias", "faltan_variables"],
)
def test_c2_payload_incompatible(tmp_path, payload):
    ruta = tmp_path / "modelo.joblib"
    joblib.dump(payload, ruta)
    with pytest.raises(cargador.ModeloIncompatible):
        cargador.cargar_modelo(ruta)


# --- C3: inferencia -------------------------------------------------------------------------


@pytest.mark.parametrize(
    "probabilidad, decision",
    [(0.0, "aceptar"), (0.39, "aceptar"), (0.4, "verificar"), (0.79, "verificar"), (0.8, "bloquear"), (1.0, "bloquear")],
)
def test_c3_decidir(probabilidad, decision):
    assert inference.decidir(probabilidad) == decision


def test_c3_predecir_con_modelo_inyectado(caso_ok):
    resultado = inference.predecir(TransaccionEntrada(**caso_ok), modelo_falso(0.9))
    assert isinstance(resultado, PrediccionSalida)
    assert resultado.model_dump() == {"probabilidad_fraude": 0.9, "decision": "bloquear", "version_modelo": "test"}


def test_c3_redondea_a_4_decimales(caso_ok):
    resultado = inference.predecir(TransaccionEntrada(**caso_ok), modelo_falso(0.555555))
    assert resultado.probabilidad_fraude == 0.5556


def test_c3_usa_las_medias_del_modelo(caso_ok):
    modelo = modelo_falso(0.5)
    inference.predecir(TransaccionEntrada(**{**caso_ok, "distancia_km_habitual": None}), modelo)
    fila = modelo.modelo.ultima_fila
    assert list(fila.columns) == VARIABLES
    assert fila.loc[0, "distancia_km_habitual"] == 25.5


def test_c3_predecir_con_el_modelo_real(modelo_en_disco, caso_ok):
    normal = inference.predecir(TransaccionEntrada(**caso_ok))
    sospechoso = inference.predecir(TransaccionEntrada(**PAGO_SOSPECHOSO))
    assert normal.version_modelo == VERSION_MODELO
    assert sospechoso.probabilidad_fraude > normal.probabilidad_fraude
    assert sospechoso.decision == "bloquear"
