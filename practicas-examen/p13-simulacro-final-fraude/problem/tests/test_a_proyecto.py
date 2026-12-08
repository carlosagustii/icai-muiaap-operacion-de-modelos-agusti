"""Bloque A - Proyecto con uv desde cero (NO MODIFICAR)."""
import tomllib

import pytest

from conftest import CLAVE_TEST
from fraude.config import RAIZ


def pyproject():
    ruta = RAIZ / "pyproject.toml"
    if not ruta.exists():
        pytest.fail("No existe pyproject.toml: crea el proyecto con uv init")
    with open(ruta, "rb") as fichero:
        return tomllib.load(fichero)


def nombres(lista):
    return " ".join(lista)


# --- A1: proyecto con uv ----------------------------------------------------------------


def test_a1_proyecto_empaquetado():
    datos = pyproject()
    assert datos["project"]["name"] == "fraude"
    assert "build-system" in datos, "Crea el proyecto como paquete (layout src/)"
    assert (RAIZ / "src" / "fraude" / "__init__.py").exists()


@pytest.mark.parametrize(
    "paquete", ["fastapi", "uvicorn", "pandas", "scikit-learn", "pydantic", "joblib", "python-dotenv"]
)
def test_a1_dependencias(paquete):
    assert paquete in nombres(pyproject()["project"].get("dependencies", []))


@pytest.mark.parametrize("paquete", ["pytest", "httpx"])
def test_a1_dependencias_de_desarrollo(paquete):
    datos = pyproject()
    assert paquete not in nombres(datos["project"].get("dependencies", [])), f"{paquete} es solo de desarrollo"
    assert paquete in nombres(datos.get("dependency-groups", {}).get("dev", []))


def test_a1_comando_entrenar():
    assert pyproject()["project"].get("scripts", {}).get("entrenar") == "fraude.train:main"


def test_a1_sin_comandos_rotos():
    """uv init crea un comando `fraude = "fraude:main"` que no existe: no debe quedar."""
    assert pyproject()["project"].get("scripts", {}) == {"entrenar": "fraude.train:main"}


# --- A2: que se versiona y que no ------------------------------------------------------


def test_a2_gitignore():
    ruta = RAIZ / ".gitignore"
    assert ruta.exists(), "Falta .gitignore"
    lineas = {linea.strip().rstrip("/") for linea in ruta.read_text(encoding="utf-8").splitlines()}
    for patron in [".venv", "__pycache__", "models", ".env"]:
        assert patron in lineas, f"Falta {patron} en .gitignore"


def test_a2_env_example():
    ruta = RAIZ / ".env.example"
    assert ruta.exists(), "Falta .env.example"
    contenido = ruta.read_text(encoding="utf-8")
    assert "API_KEY=" in contenido
    assert CLAVE_TEST not in contenido
