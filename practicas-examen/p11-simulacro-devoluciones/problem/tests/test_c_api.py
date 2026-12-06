"""Bloque C - API FastAPI (NO MODIFICAR)."""
import pytest
from fastapi.testclient import TestClient

import app.dependencies as dependencias
from app.main import app
from conftest import CABECERAS, artefacto_falso

cliente = TestClient(app, headers=CABECERAS)
anonimo = TestClient(app)


@pytest.fixture
def con_artefacto_falso():
    app.dependency_overrides[dependencias.obtener_artefacto] = artefacto_falso
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def artefacto_prohibido():
    """Sin API key valida el artefacto no debe llegar a cargarse."""

    def no_debe_llamarse():
        raise AssertionError("Sin API key no se debe cargar el modelo")

    app.dependency_overrides[dependencias.obtener_artefacto] = no_debe_llamarse
    yield
    app.dependency_overrides.clear()


def test_c0_health_publico():
    assert anonimo.get("/health").json() == {"status": "ok"}


# --- C1: 503 si no hay modelo -------------------------------------------------------------


@pytest.mark.parametrize("fallo", [FileNotFoundError, dependencias.ModeloIncompatible])
def test_c1_503_si_no_hay_modelo(monkeypatch, caso_ok, fallo):
    def sin_modelo():
        raise fallo("C:/ruta/secreta/models/devoluciones")

    monkeypatch.setattr(dependencias, "cargar_artefacto", sin_modelo)
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 503
    assert respuesta.json() == {"detail": "Modelo no disponible"}


def test_c1_obtener_artefacto_real(artefacto_en_disco):
    assert dependencias.obtener_artefacto().manifiesto.version_modelo == "1.0.0"


# --- C2: API key ----------------------------------------------------------------------------


def test_c2_sin_cabecera_401(artefacto_prohibido, caso_ok):
    respuesta = anonimo.post("/predict", json=caso_ok)
    assert respuesta.status_code == 401
    assert respuesta.json() == {"detail": "API key incorrecta o ausente"}


def test_c2_clave_incorrecta_401(artefacto_prohibido, caso_ok):
    respuesta = anonimo.post("/predict", json=caso_ok, headers={"X-API-Key": "mala"})
    assert respuesta.status_code == 401


def test_c2_sin_api_key_configurada_401(monkeypatch, artefacto_prohibido, caso_ok):
    monkeypatch.delenv("API_KEY", raising=False)
    assert cliente.post("/predict", json=caso_ok).status_code == 401


# --- C3: POST /predict y GET /modelo --------------------------------------------------------


def test_c3_predict_ok(con_artefacto_falso, caso_ok):
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 200
    assert respuesta.json() == {
        "probabilidad_devolucion": 0.8,
        "riesgo": "alto",
        "version_modelo": "test",
    }


def test_c3_predict_con_el_modelo_real(artefacto_en_disco, caso_ok):
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 200
    assert respuesta.json()["version_modelo"] == "1.0.0"


@pytest.mark.parametrize(
    "cambio, campo", [({"precio_eur": 0}, "precio_eur"), ({"cupon_descuento": True}, "cupon_descuento")]
)
def test_c3_422_por_campo(con_artefacto_falso, caso_ok, cambio, campo):
    caso_ok.update(cambio)
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 422
    assert campo in respuesta.json()["detail"][0]["loc"]


def test_c3_422_regla_primera_compra(con_artefacto_falso, caso_ok):
    caso_ok.update(es_primera_compra=True, devoluciones_previas=3)
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 422
    assert "primera compra" in respuesta.json()["detail"][0]["msg"]


def test_c3_modelo_ok(con_artefacto_falso):
    respuesta = cliente.get("/modelo")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"version_modelo": "test", "metricas": {"f1": 0.5}}


def test_c3_modelo_exige_api_key(artefacto_prohibido):
    assert anonimo.get("/modelo").status_code == 401


def test_c3_openapi():
    rutas = anonimo.get("/openapi.json").json()["paths"]
    operacion = rutas["/predict"]["post"]
    assert operacion["tags"] == ["prediccion"]
    assert operacion.get("summary"), "Falta un summary en POST /predict"
    assert "401" in operacion["responses"]
    assert "503" in operacion["responses"]
    esquema = operacion["requestBody"]["content"]["application/json"]["schema"]
    assert esquema["$ref"].endswith("/PedidoEntrada")
    assert "/modelo" in rutas and "get" in rutas["/modelo"]
