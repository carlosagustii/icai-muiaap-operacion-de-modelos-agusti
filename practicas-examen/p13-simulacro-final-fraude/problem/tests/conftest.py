"""Fixtures comunes (NO MODIFICAR)."""
from dataclasses import dataclass

import pytest

from fraude import train
from fraude.config import RUTA_MODELO
from fraude.data.preprocesado import VARIABLES
from fraude.model.cargador import ModeloCargado

CLAVE_TEST = "clave-de-test"
CABECERAS = {"X-API-Key": CLAVE_TEST}
MEDIAS_TEST = {"distancia_km_habitual": 25.5, "antiguedad_tarjeta_meses": 60.0}

CASO_OK = {
    "importe_eur": 120.5,
    "hora": 13,
    "pais": "ES",
    "canal": "app",
    "es_cliente_nuevo": False,
    "intentos_fallidos_24h": 0,
    "distancia_km_habitual": 3.2,
    "antiguedad_tarjeta_meses": 48,
}


@pytest.fixture(autouse=True)
def api_key_de_test(monkeypatch):
    """Todos los tests se ejecutan con API_KEY=clave-de-test, haya o no un .env."""
    monkeypatch.setenv("API_KEY", CLAVE_TEST)


@pytest.fixture(scope="session")
def modelo_en_disco():
    """Garantiza que existe models/modelo_fraude.joblib (equivale a uv run entrenar)."""
    if not RUTA_MODELO.exists():
        modelo, medias, _ = train.entrenar()
        train.guardar(modelo, medias)
    return RUTA_MODELO


@pytest.fixture
def caso_ok():
    return dict(CASO_OK)


@dataclass
class ModeloFalso:
    """Doble de prueba: siempre devuelve la misma probabilidad y guarda la ultima fila."""

    probabilidad: float
    ultima_fila: object = None

    def predict_proba(self, fila):
        self.ultima_fila = fila
        return [[1 - self.probabilidad, self.probabilidad]]


def modelo_falso(probabilidad: float = 0.9) -> ModeloCargado:
    return ModeloCargado(
        modelo=ModeloFalso(probabilidad), version="test", variables=list(VARIABLES), medias=dict(MEDIAS_TEST)
    )
