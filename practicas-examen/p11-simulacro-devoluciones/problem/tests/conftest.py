"""Fixtures comunes (NO MODIFICAR)."""
from dataclasses import dataclass
from types import SimpleNamespace

import pytest

from devoluciones import train
from devoluciones.config import FICHERO_MANIFIESTO, RUTA_ARTEFACTO
from devoluciones.model.artefacto import Artefacto

CLAVE_TEST = "clave-de-test"
CABECERAS = {"X-API-Key": CLAVE_TEST}

CASO_OK = {
    "precio_eur": 59.9,
    "categoria": "hogar",
    "dias_entrega": 3,
    "talla_distinta": False,
    "devoluciones_previas": 1,
    "valoracion_producto": 4.5,
    "es_primera_compra": False,
}


@pytest.fixture(autouse=True)
def api_key_de_test(monkeypatch):
    """Todos los tests se ejecutan con API_KEY=clave-de-test, haya o no un .env."""
    monkeypatch.setenv("API_KEY", CLAVE_TEST)


@pytest.fixture(scope="session")
def artefacto_en_disco():
    """Garantiza que existe models/devoluciones/ (equivale a uv run entrenar)."""
    if not (RUTA_ARTEFACTO / FICHERO_MANIFIESTO).exists():
        modelo, metricas = train.entrenar()
        train.guardar_artefacto(modelo, metricas)
    return RUTA_ARTEFACTO


@pytest.fixture
def caso_ok():
    return dict(CASO_OK)


@dataclass
class ModeloFalso:
    """Doble de prueba: siempre devuelve la misma probabilidad."""

    probabilidad: float

    def predict_proba(self, fila):
        return [[1 - self.probabilidad, self.probabilidad]]


def artefacto_falso(probabilidad: float = 0.8) -> Artefacto:
    manifiesto = SimpleNamespace(version_modelo="test", metricas={"f1": 0.5})
    return Artefacto(modelo=ModeloFalso(probabilidad), manifiesto=manifiesto)
