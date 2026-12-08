"""Bloque D - API FastAPI con API key (NO MODIFICAR)."""
import pytest
from fastapi.testclient import TestClient

import app.dependencies as dependencias
from app import config
from app.main import app
from conftest import CABECERAS, modelo_falso

cliente = TestClient(app, headers=CABECERAS)
anonimo = TestClient(app)


@pytest.fixture
def con_modelo_falso():
    app.dependency_overrides[dependencias.obtener_modelo] = modelo_falso
    yield
    app.dependency_overrides.clear()


@pytest.fixture
def modelo_prohibido():
    """Sin API key valida el modelo no debe llegar a cargarse."""

    def no_debe_llamarse():
        raise AssertionError("Sin API key no se debe cargar el modelo")

    app.dependency_overrides[dependencias.obtener_modelo] = no_debe_llamarse
    yield
    app.dependency_overrides.clear()


# --- D1: la API key se lee del entorno al llamar ------------------------------------------


def test_d1_api_key_del_entorno(monkeypatch):
    monkeypatch.setenv("API_KEY", "otra-clave")
    assert config.obtener_api_key() == "otra-clave"


@pytest.mark.parametrize("valor", [None, ""])
def test_d1_sin_api_key(monkeypatch, valor):
    if valor is None:
        monkeypatch.delenv("API_KEY", raising=False)
    else:
        monkeypatch.setenv("API_KEY", valor)
    assert config.obtener_api_key() is None


# --- D2: 503 si no hay modelo -------------------------------------------------------------


@pytest.mark.parametrize("fallo", [FileNotFoundError, dependencias.ModeloIncompatible])
def test_d2_503_si_no_hay_modelo(monkeypatch, caso_ok, fallo):
    def sin_modelo():
        raise fallo("C:/ruta/secreta/modelo.joblib")

    monkeypatch.setattr(dependencias, "cargar_modelo", sin_modelo)
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 503
    assert respuesta.json() == {"detail": "Modelo no disponible"}


def test_d2_obtener_modelo_real(modelo_en_disco):
    assert dependencias.obtener_modelo().version == "2.1.0"


# --- D3: API key ----------------------------------------------------------------------------


def test_d3_sin_cabecera_401(modelo_prohibido, caso_ok):
    respuesta = anonimo.post("/predict", json=caso_ok)
    assert respuesta.status_code == 401
    assert respuesta.json() == {"detail": "API key incorrecta o ausente"}


def test_d3_clave_incorrecta_401(modelo_prohibido, caso_ok):
    assert anonimo.post("/predict", json=caso_ok, headers={"X-API-Key": "mala"}).status_code == 401


def test_d3_sin_api_key_configurada_401(monkeypatch, modelo_prohibido, caso_ok):
    monkeypatch.delenv("API_KEY", raising=False)
    assert cliente.post("/predict", json=caso_ok).status_code == 401


# --- D4: app, routers y POST /predict -----------------------------------------------------


def test_d4_routers_registrados():
    rutas = anonimo.get("/openapi.json").json()["paths"]
    assert "/health" in rutas, "Registra el router de health con include_router"
    assert "/predict" in rutas, "Registra el router de predict con include_router"


def test_d4_health_publico():
    respuesta = anonimo.get("/health")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok"}


def test_d4_predict_ok(con_modelo_falso, caso_ok):
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 200
    assert respuesta.json() == {"probabilidad_fraude": 0.9, "decision": "bloquear", "version_modelo": "test"}


def test_d4_predict_con_nulos(con_modelo_falso, caso_ok):
    caso_ok.update(distancia_km_habitual=None, antiguedad_tarjeta_meses=None, intentos_fallidos_24h=None)
    assert cliente.post("/predict", json=caso_ok).status_code == 200


def test_d4_predict_con_el_modelo_real(modelo_en_disco, caso_ok):
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 200
    assert respuesta.json()["version_modelo"] == "2.1.0"


@pytest.mark.parametrize(
    "cambio, campo", [({"hora": 24}, "hora"), ({"cvv": "123"}, "cvv")]
)
def test_d4_422_por_campo(con_modelo_falso, caso_ok, cambio, campo):
    caso_ok.update(cambio)
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 422
    assert campo in respuesta.json()["detail"][0]["loc"]


def test_d4_422_regla_cliente_nuevo(con_modelo_falso, caso_ok):
    caso_ok.update(es_cliente_nuevo=True, antiguedad_tarjeta_meses=30)
    respuesta = cliente.post("/predict", json=caso_ok)
    assert respuesta.status_code == 422
    assert "12 meses" in respuesta.json()["detail"][0]["msg"]


def test_d4_405_metodo_incorrecto():
    assert cliente.get("/predict").status_code == 405


def test_d4_openapi():
    operacion = anonimo.get("/openapi.json").json()["paths"]["/predict"]["post"]
    assert operacion["tags"] == ["prediccion"]
    esquema = operacion["requestBody"]["content"]["application/json"]["schema"]
    assert esquema["$ref"].endswith("/TransaccionEntrada")


def test_d4_get_modelo(con_modelo_falso):
    respuesta = cliente.get("/modelo")
    assert respuesta.status_code == 200
    datos = respuesta.json()
    assert datos["version"] == "test"
    assert datos["variables"][0] == "importe_eur"
    assert datos["medias"]["distancia_km_habitual"] == 25.5


def test_d4_get_modelo_exige_api_key(modelo_prohibido):
    assert anonimo.get("/modelo").status_code == 401


def test_d4_get_modelo_503(monkeypatch):
    def sin_modelo():
        raise FileNotFoundError("no hay")

    monkeypatch.setattr(dependencias, "cargar_modelo", sin_modelo)
    assert cliente.get("/modelo").status_code == 503
