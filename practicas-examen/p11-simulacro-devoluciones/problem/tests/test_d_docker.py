"""Bloque D - Docker (NO MODIFICAR). Comprueba el texto de los ficheros, no construye la imagen."""
import re

import pytest

from devoluciones.config import RAIZ


def instrucciones():
    """Instrucciones del Dockerfile, sin comentarios ni lineas vacias, con las continuaciones unidas."""
    texto = (RAIZ / "Dockerfile").read_text(encoding="utf-8").replace("\\\n", " ")
    return [linea.strip() for linea in texto.splitlines() if linea.strip() and not linea.strip().startswith("#")]


def posicion(predicado):
    for indice, linea in enumerate(instrucciones()):
        if predicado(linea):
            return indice
    pytest.fail("No se encuentra la instruccion esperada en el Dockerfile")


def primera_sync():
    return posicion(lambda l: l.startswith("RUN") and "uv sync" in l and "--no-install-project" in l)


# --- D1: Dockerfile ----------------------------------------------------------------------


def test_d1_partes_dadas_intactas():
    lineas = instrucciones()
    assert lineas[0].startswith("FROM python:3.12")
    assert any(l.startswith("COPY --from=ghcr.io/astral-sh/uv") for l in lineas)
    assert "WORKDIR /app" in lineas
    primera_sync()


def test_d1a_copia_el_proyecto_despues_de_las_dependencias():
    copia = posicion(lambda l: re.fullmatch(r"COPY \. (\.|/app/?)", l) is not None)
    assert copia > primera_sync(), "Copia el codigo DESPUES de instalar las dependencias (cache de capas)"


def test_d1b_instala_el_proyecto():
    copia = posicion(lambda l: re.fullmatch(r"COPY \. (\.|/app/?)", l) is not None)
    sync = posicion(lambda l: l.startswith("RUN") and "uv sync" in l and "--no-install-project" not in l)
    assert sync > copia


def test_d1c_genera_el_modelo_en_la_imagen():
    copia = posicion(lambda l: re.fullmatch(r"COPY \. (\.|/app/?)", l) is not None)
    entrena = posicion(lambda l: l.startswith("RUN") and "entrenar" in l)
    assert entrena > copia


def test_d1d_expone_el_puerto():
    assert "EXPOSE 8000" in instrucciones()


def test_d1e_arranca_uvicorn_en_todas_las_interfaces():
    ultima = instrucciones()[-1]
    assert ultima.startswith("CMD"), "La ultima instruccion debe ser el CMD"
    for pieza in ["uvicorn", "app.main:app", "0.0.0.0", "8000"]:
        assert pieza in ultima, f"Falta {pieza} en el CMD"


# --- D2: .dockerignore --------------------------------------------------------------------


def test_d2_dockerignore():
    ruta = RAIZ / ".dockerignore"
    assert ruta.exists(), "Falta .dockerignore"
    lineas = {l.strip().rstrip("/") for l in ruta.read_text(encoding="utf-8").splitlines()}
    for patron in [".venv", ".env", "models"]:
        assert patron in lineas, f"Falta {patron} en .dockerignore"


# --- D3: comandos -----------------------------------------------------------------------


def comandos():
    return (RAIZ / "COMANDOS_DOCKER.md").read_text(encoding="utf-8")


def test_d3_sin_huecos():
    assert "____" not in comandos(), "Quedan huecos ____ sin rellenar"


def test_d3_build():
    assert re.search(r"docker build -t devoluciones-api:1\.0 \.", comandos())


def test_d3_run():
    linea = next((l for l in comandos().splitlines() if l.strip().startswith("docker run")), "")
    assert "-p 8000:8000" in linea, "Publica el puerto 8000 del contenedor en el 8000 de tu PC"
    assert "--env-file .env" in linea or "-e API_KEY" in linea, "La API key se pasa al arrancar, no va en la imagen"
    assert linea.rstrip().endswith("devoluciones-api:1.0")
