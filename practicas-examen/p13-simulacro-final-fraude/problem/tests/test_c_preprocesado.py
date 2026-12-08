"""Bloque C - Preprocesado (NO MODIFICAR)."""
import pandas as pd
import pytest

from conftest import CASO_OK, MEDIAS_TEST
from fraude.data.preprocesado import VARIABLES, preparar
from fraude.schemas import TransaccionEntrada

OTRO = {**CASO_OK, "importe_eur": 900.0, "pais": "OTRO"}
SIN_OPCIONALES = {k: v for k, v in CASO_OK.items() if k not in MEDIAS_TEST and k != "intentos_fallidos_24h"}

# --- C1: tipos de entrada ---------------------------------------------------------------


def test_c1_desde_dict():
    df = preparar(dict(CASO_OK), MEDIAS_TEST)
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 1


def test_c1_desde_lista_de_dicts():
    assert len(preparar([dict(CASO_OK), dict(OTRO)], MEDIAS_TEST)) == 2


def test_c1_desde_dataframe():
    assert len(preparar(pd.DataFrame([CASO_OK, OTRO]), MEDIAS_TEST)) == 2


def test_c1_desde_modelo_pydantic():
    df = preparar(TransaccionEntrada(**CASO_OK), MEDIAS_TEST)
    assert df.loc[0, "importe_eur"] == 120.5


def test_c1_tipo_no_soportado():
    with pytest.raises(TypeError):
        preparar("un pago", MEDIAS_TEST)


# --- C1: columnas -----------------------------------------------------------------------


def test_c1_orden_del_modelo_y_sin_columnas_extra():
    desordenado = pd.DataFrame([{**CASO_OK, "id_pago": "TX-1"}])[["id_pago", *reversed(VARIABLES)]]
    assert list(preparar(desordenado, MEDIAS_TEST).columns) == VARIABLES


def test_c1_falta_una_columna():
    datos = dict(CASO_OK)
    del datos["canal"]
    with pytest.raises(ValueError, match="canal"):
        preparar(datos, MEDIAS_TEST)


# --- C1: vacios -------------------------------------------------------------------------


def test_c1_vacios_con_la_media_del_entrenamiento():
    df = preparar({**CASO_OK, "distancia_km_habitual": None, "antiguedad_tarjeta_meses": None}, MEDIAS_TEST)
    assert df.loc[0, "distancia_km_habitual"] == 25.5
    assert df.loc[0, "antiguedad_tarjeta_meses"] == 60.0


def test_c1_intentos_vacios_son_cero():
    assert preparar({**CASO_OK, "intentos_fallidos_24h": None}, MEDIAS_TEST).loc[0, "intentos_fallidos_24h"] == 0


def test_c1_la_media_no_es_la_del_lote():
    lote = [{**CASO_OK, "distancia_km_habitual": 1000.0}, {**CASO_OK, "distancia_km_habitual": None}]
    assert preparar(lote, MEDIAS_TEST).loc[1, "distancia_km_habitual"] == 25.5


def test_c1_pago_sin_opcionales_queda_sin_vacios():
    df = preparar(TransaccionEntrada(**SIN_OPCIONALES), MEDIAS_TEST)
    assert not df.isna().any().any()


def test_c1_no_modifica_el_dataframe_de_entrada():
    original = pd.DataFrame([{**CASO_OK, "distancia_km_habitual": None}])
    preparar(original, MEDIAS_TEST)
    assert original["distancia_km_habitual"].isna().all()
