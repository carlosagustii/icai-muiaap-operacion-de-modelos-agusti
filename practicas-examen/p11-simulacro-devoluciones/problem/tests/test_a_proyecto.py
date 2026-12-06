"""Bloque A - Proyecto y entorno (NO MODIFICAR)."""
import tomllib

from conftest import CLAVE_TEST
from devoluciones.config import RAIZ


def pyproject():
    with open(RAIZ / "pyproject.toml", "rb") as fichero:
        return tomllib.load(fichero)


def nombres(lista):
    return " ".join(lista)


# --- A1: pyproject.toml ---------------------------------------------------------------


def test_a1_servidor_para_la_api():
    dependencias = nombres(pyproject()["project"]["dependencies"])
    assert "fastapi" in dependencias
    assert "uvicorn" in dependencias


def test_a1_herramientas_solo_de_desarrollo():
    datos = pyproject()
    produccion = nombres(datos["project"]["dependencies"])
    desarrollo = nombres(datos.get("dependency-groups", {}).get("dev", []))
    for herramienta in ["pytest", "ruff"]:
        assert herramienta not in produccion, f"{herramienta} no es una dependencia de produccion"
        assert herramienta in desarrollo, f"Falta {herramienta} en el grupo dev"


def test_a1_comando_entrenar():
    assert pyproject()["project"].get("scripts", {}).get("entrenar") == "devoluciones.train:main"


# --- A2: que se versiona y que no ------------------------------------------------------


def test_a2_gitignore():
    lineas = [linea.strip() for linea in (RAIZ / ".gitignore").read_text(encoding="utf-8").splitlines()]
    for patron in [".venv", "models/", ".env"]:
        assert patron in lineas, f"Falta {patron} en .gitignore"


def test_a2_env_example():
    ruta = RAIZ / ".env.example"
    assert ruta.exists(), "Falta .env.example"
    contenido = ruta.read_text(encoding="utf-8")
    assert "API_KEY=" in contenido
    assert "API_URL=" in contenido
    assert CLAVE_TEST not in contenido
