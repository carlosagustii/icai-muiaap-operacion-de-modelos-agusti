"""Fixtures comunes (NO MODIFICAR)."""
from dataclasses import dataclass

import pytest

from patinetes import train
from patinetes.config import RUTA_MODELO
from patinetes.model.cargador import ModeloCargado

CLAVE_TEST = "clave-de-test"
CABECERAS = {"X-API-Key": CLAVE_TEST}
MEDIAS_TEST = {"bateria_pct": 55.5, "temperatura_c": 12.25}

CASO_OK = {
    "km_recorridos": 3200.0,
    "edad_meses": 14,
    "viajes_ultima_semana": 85,
    "bateria_pct": 72.0,
    "temperatura_c": 18.0,
    "zona": "centro",
}


@pytest.fixture(autouse=True)
def api_key_de_test(monkeypatch):
    """Todos los tests se ejecutan con API_KEY=clave-de-test, haya o no un .env."""
    monkeypatch.setenv("API_KEY", CLAVE_TEST)


@pytest.fixture(scope="session")
def modelo_en_disco():
    """Garantiza que existe models/modelo_patinetes.joblib (equivale a uv run entrenar)."""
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


def modelo_falso(probabilidad: float = 0.8) -> ModeloCargado:
    return ModeloCargado(modelo=ModeloFalso(probabilidad), version="test", medias=dict(MEDIAS_TEST))
