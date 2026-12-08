"""Bloque B - Contratos Pydantic (NO MODIFICAR)."""
import pytest
from pydantic import ValidationError

from fraude.schemas import PrediccionSalida, TransaccionEntrada

# --- B1: TransaccionEntrada ---------------------------------------------------------------


def test_b1_caso_valido(caso_ok):
    pago = TransaccionEntrada(**caso_ok)
    assert pago.hora == 13
    assert pago.pais == "ES"


def test_b1_opcionales_pueden_faltar(caso_ok):
    for campo in ["intentos_fallidos_24h", "distancia_km_habitual", "antiguedad_tarjeta_meses"]:
        del caso_ok[campo]
    pago = TransaccionEntrada(**caso_ok)
    assert pago.intentos_fallidos_24h is None
    assert pago.distancia_km_habitual is None
    assert pago.antiguedad_tarjeta_meses is None


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("importe_eur", 0),
        ("importe_eur", 10000.01),
        ("hora", -1),
        ("hora", 24),
        ("intentos_fallidos_24h", 21),
        ("distancia_km_habitual", -0.5),
        ("antiguedad_tarjeta_meses", 241),
        ("pais", "IT"),
        ("canal", "telefono"),
    ],
)
def test_b1_fuera_de_rango(caso_ok, campo, valor):
    caso_ok[campo] = valor
    with pytest.raises(ValidationError) as error:
        TransaccionEntrada(**caso_ok)
    assert error.value.errors()[0]["loc"] == (campo,)


def test_b1_limites_incluidos(caso_ok):
    caso_ok.update(importe_eur=10000, hora=23, intentos_fallidos_24h=20, antiguedad_tarjeta_meses=240)
    TransaccionEntrada(**caso_ok)


@pytest.mark.parametrize("texto", [" es ", "Es", "ES"])
def test_b1_pais_en_mayusculas(caso_ok, texto):
    caso_ok["pais"] = texto
    assert TransaccionEntrada(**caso_ok).pais == "ES"


@pytest.mark.parametrize("texto", [" WEB ", "Web", "web"])
def test_b1_canal_en_minusculas(caso_ok, texto):
    caso_ok["canal"] = texto
    assert TransaccionEntrada(**caso_ok).canal == "web"


def test_b1_campo_desconocido(caso_ok):
    caso_ok["cvv"] = "123"
    with pytest.raises(ValidationError):
        TransaccionEntrada(**caso_ok)


def test_b1_falta_un_campo_obligatorio(caso_ok):
    del caso_ok["pais"]
    with pytest.raises(ValidationError):
        TransaccionEntrada(**caso_ok)


def test_b1_regla_cliente_nuevo(caso_ok):
    caso_ok.update(es_cliente_nuevo=True, antiguedad_tarjeta_meses=13)
    with pytest.raises(ValidationError, match="Un cliente nuevo no puede tener una tarjeta de mas de 12 meses"):
        TransaccionEntrada(**caso_ok)


@pytest.mark.parametrize(
    "nuevo, meses", [(True, 12), (True, None), (False, 200)], ids=["nuevo_12", "nuevo_sin_dato", "antiguo_200"]
)
def test_b1_regla_cliente_nuevo_casos_validos(caso_ok, nuevo, meses):
    caso_ok.update(es_cliente_nuevo=nuevo, antiguedad_tarjeta_meses=meses)
    TransaccionEntrada(**caso_ok)


def test_b1_campos_documentados():
    propiedades = TransaccionEntrada.model_json_schema()["properties"]
    for campo in ["importe_eur", "hora"]:
        assert propiedades[campo].get("description"), f"Falta description en {campo}"


# --- B2: PrediccionSalida ---------------------------------------------------------------


def test_b2_salida_valida():
    salida = PrediccionSalida(probabilidad_fraude=0.42, decision="verificar", version_modelo="2.1.0")
    assert salida.decision == "verificar"


@pytest.mark.parametrize(
    "cambio",
    [
        {"probabilidad_fraude": 1.5},
        {"probabilidad_fraude": -0.1},
        {"decision": "denegar"},
        {"version_modelo": ""},
        {"extra": 1},
    ],
)
def test_b2_salida_invalida(cambio):
    datos = {"probabilidad_fraude": 0.42, "decision": "verificar", "version_modelo": "2.1.0", **cambio}
    with pytest.raises(ValidationError):
        PrediccionSalida(**datos)
