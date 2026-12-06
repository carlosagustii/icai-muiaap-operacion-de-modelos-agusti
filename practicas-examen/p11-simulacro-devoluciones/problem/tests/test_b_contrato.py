"""Bloque B - Contratos de entrada y salida (NO MODIFICAR)."""
import pytest
from pydantic import ValidationError

from devoluciones.schemas import PedidoEntrada, PrediccionSalida

# --- B1: PedidoEntrada ------------------------------------------------------------------


def test_b1_caso_valido(caso_ok):
    pedido = PedidoEntrada(**caso_ok)
    assert pedido.dias_entrega == 3
    assert pedido.categoria == "hogar"


@pytest.mark.parametrize(
    "campo, valor",
    [
        ("precio_eur", 0),
        ("precio_eur", 2000.01),
        ("dias_entrega", 0),
        ("dias_entrega", 31),
        ("devoluciones_previas", -1),
        ("devoluciones_previas", 51),
        ("valoracion_producto", 0.9),
        ("valoracion_producto", 5.1),
        ("categoria", "juguetes"),
    ],
)
def test_b1_fuera_de_rango(caso_ok, campo, valor):
    caso_ok[campo] = valor
    with pytest.raises(ValidationError) as error:
        PedidoEntrada(**caso_ok)
    assert error.value.errors()[0]["loc"] == (campo,)


def test_b1_limites_incluidos(caso_ok):
    caso_ok.update(precio_eur=2000, dias_entrega=30, valoracion_producto=1, devoluciones_previas=50)
    PedidoEntrada(**caso_ok)


@pytest.mark.parametrize("texto", [" ROPA ", "Ropa", "ropa  "])
def test_b1_categoria_normalizada(caso_ok, texto):
    caso_ok["categoria"] = texto
    assert PedidoEntrada(**caso_ok).categoria == "ropa"


def test_b1_campo_desconocido(caso_ok):
    caso_ok["cupon_descuento"] = True
    with pytest.raises(ValidationError):
        PedidoEntrada(**caso_ok)


def test_b1_falta_un_campo(caso_ok):
    del caso_ok["talla_distinta"]
    with pytest.raises(ValidationError):
        PedidoEntrada(**caso_ok)


def test_b1_regla_primera_compra(caso_ok):
    caso_ok.update(es_primera_compra=True, devoluciones_previas=2)
    with pytest.raises(ValidationError, match="Un cliente en su primera compra no puede tener devoluciones previas"):
        PedidoEntrada(**caso_ok)


def test_b1_primera_compra_sin_devoluciones_es_valida(caso_ok):
    caso_ok.update(es_primera_compra=True, devoluciones_previas=0)
    assert PedidoEntrada(**caso_ok).es_primera_compra is True


# --- B2: PrediccionSalida ---------------------------------------------------------------


def test_b2_salida_valida():
    salida = PrediccionSalida(probabilidad_devolucion=0.42, riesgo="medio", version_modelo="1.0.0")
    assert salida.riesgo == "medio"


@pytest.mark.parametrize(
    "cambio",
    [
        {"probabilidad_devolucion": 1.5},
        {"probabilidad_devolucion": -0.1},
        {"riesgo": "altisimo"},
        {"version_modelo": ""},
        {"extra": 1},
    ],
)
def test_b2_salida_invalida(cambio):
    datos = {"probabilidad_devolucion": 0.42, "riesgo": "medio", "version_modelo": "1.0.0", **cambio}
    with pytest.raises(ValidationError):
        PrediccionSalida(**datos)
