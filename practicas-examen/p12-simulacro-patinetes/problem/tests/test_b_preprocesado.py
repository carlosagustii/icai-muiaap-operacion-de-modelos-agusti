"""Bloque B - Preprocesado (NO MODIFICAR)."""
import pandas as pd
import pytest

from conftest import CASO_OK, MEDIAS_TEST
from patinetes.data.preprocesado import VARIABLES, ZONA_DESCONOCIDA, a_dataframe, preparar
from patinetes.schemas import PatineteEntrada

OTRO = {**CASO_OK, "km_recorridos": 15000.0, "zona": "costa"}

# --- B1a: a_dataframe ------------------------------------------------------------------


def test_b1_desde_dict():
    df = a_dataframe(dict(CASO_OK))
    assert isinstance(df, pd.DataFrame)
    assert len(df) == 1
    assert df.loc[0, "km_recorridos"] == 3200.0


def test_b1_desde_lista_de_dicts():
    assert len(a_dataframe([dict(CASO_OK), dict(OTRO)])) == 2


def test_b1_desde_modelo_pydantic():
    df = a_dataframe(PatineteEntrada(**CASO_OK))
    assert len(df) == 1
    assert df.loc[0, "zona"] == "centro"


def test_b1_desde_lista_de_modelos_pydantic():
    assert len(a_dataframe([PatineteEntrada(**CASO_OK), PatineteEntrada(**OTRO)])) == 2


def test_b1_desde_dataframe_sin_modificar_el_original():
    original = pd.DataFrame([CASO_OK])
    copia = a_dataframe(original)
    copia.loc[0, "km_recorridos"] = -1
    assert original.loc[0, "km_recorridos"] == 3200.0


def test_b1_tipo_no_soportado():
    with pytest.raises(TypeError):
        a_dataframe("esto no es un patinete")


# --- B1b: preparar ----------------------------------------------------------------------


def test_b1_columnas_en_el_orden_del_modelo():
    desordenado = pd.DataFrame([CASO_OK])[list(reversed(VARIABLES))]
    df = preparar(desordenado, MEDIAS_TEST)
    assert list(df.columns) == VARIABLES


def test_b1_columnas_extra_fuera():
    df = preparar({**CASO_OK, "id_patinete": "P-0042"}, MEDIAS_TEST)
    assert list(df.columns) == VARIABLES


def test_b1_falta_una_columna():
    datos = dict(CASO_OK)
    del datos["viajes_ultima_semana"]
    with pytest.raises(ValueError, match="viajes_ultima_semana"):
        preparar(datos, MEDIAS_TEST)


def test_b1_nulos_con_la_media_del_entrenamiento():
    df = preparar({**CASO_OK, "bateria_pct": None, "temperatura_c": None}, MEDIAS_TEST)
    assert df.loc[0, "bateria_pct"] == 55.5
    assert df.loc[0, "temperatura_c"] == 12.25


def test_b1_nulos_no_con_la_media_del_lote():
    """En inferencia la media NO se calcula con los datos que llegan: es la del entrenamiento."""
    lote = [{**CASO_OK, "bateria_pct": 100.0}, {**CASO_OK, "bateria_pct": None}]
    df = preparar(lote, MEDIAS_TEST)
    assert df.loc[1, "bateria_pct"] == 55.5


def test_b1_zona_vacia():
    df = preparar({**CASO_OK, "zona": None}, MEDIAS_TEST)
    assert df.loc[0, "zona"] == ZONA_DESCONOCIDA


def test_b1_sin_nulos_al_terminar():
    entrada = PatineteEntrada(km_recorridos=100, edad_meses=2, viajes_ultima_semana=10)
    df = preparar(entrada, MEDIAS_TEST)
    assert not df.isna().any().any()


def test_b1_no_modifica_el_dataframe_de_entrada():
    original = pd.DataFrame([{**CASO_OK, "bateria_pct": None}])
    preparar(original, MEDIAS_TEST)
    assert original["bateria_pct"].isna().all()
