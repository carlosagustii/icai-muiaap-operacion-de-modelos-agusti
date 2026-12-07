"""Bloque D - uvicorn, curl y Docker (NO MODIFICAR). Comprueba el texto, no ejecuta nada."""
import json
import re

import pytest

from patinetes.config import RAIZ
from patinetes.schemas import PatineteEntrada

# --- D1: Dockerfile ----------------------------------------------------------------------


def instrucciones():
    ruta = RAIZ / "Dockerfile"
    if not ruta.exists():
        pytest.fail("Falta el Dockerfile")
    texto = ruta.read_text(encoding="utf-8").replace("\\\n", " ")
    return [l.strip() for l in texto.splitlines() if l.strip() and not l.strip().startswith("#")]


def posiciones(predicado):
    return [i for i, l in enumerate(instrucciones()) if predicado(l)]


def es_copia_del_codigo(linea):
    return re.fullmatch(r"COPY \. (\.|/app/?)", linea) is not None


def test_d1_base_y_uv():
    lineas = instrucciones()
    assert re.match(r"FROM python:3\.1\d-slim", lineas[0]), "Usa una imagen python:3.1x-slim"
    assert any("astral-sh/uv" in l or "pip install uv" in l for l in lineas), "Instala uv en la imagen"
    assert any(l.startswith("WORKDIR") for l in lineas)


def test_d1_dependencias_desde_el_lock():
    syncs = [l for l in instrucciones() if l.startswith("RUN") and "uv sync" in l]
    assert syncs, "Falta RUN uv sync"
    assert any("--frozen" in l for l in syncs), "Instala exactamente lo del uv.lock (--frozen)"
    assert all("--no-dev" in l for l in syncs), "En la imagen no van las dependencias de desarrollo"


def test_d1_el_proyecto_se_instala_con_el_codigo_copiado():
    copias = posiciones(es_copia_del_codigo)
    assert copias, "Falta copiar el codigo (COPY . .)"
    instalaciones = posiciones(lambda l: l.startswith("RUN") and "uv sync" in l and "--no-install-project" not in l)
    assert instalaciones and max(instalaciones) > copias[0], "El proyecto se instala despues de copiar el codigo"


def test_d1_genera_el_modelo():
    copias = posiciones(es_copia_del_codigo)
    entrena = posiciones(lambda l: l.startswith("RUN") and "entrenar" in l)
    assert entrena and copias and entrena[0] > copias[0], "models/ no esta en el repo: entrena dentro de la imagen"


def test_d1_puerto_y_arranque():
    lineas = instrucciones()
    assert "EXPOSE 8000" in lineas
    assert lineas[-1].startswith("CMD"), "La ultima instruccion debe ser el CMD"
    for pieza in ["uvicorn", "app.main:app", "0.0.0.0", "8000"]:
        assert pieza in lineas[-1], f"Falta {pieza} en el CMD"
    assert "--reload" not in lineas[-1], "--reload es solo para desarrollo"


# --- D2-D4: COMANDOS.md ---------------------------------------------------------------------


def comandos():
    ruta = RAIZ / "COMANDOS.md"
    return ruta.read_text(encoding="utf-8") if ruta.exists() else ""


def linea_que_empieza(prefijo):
    return [l.strip() for l in comandos().splitlines() if l.strip().startswith(prefijo)]


def test_d_sin_huecos():
    assert comandos(), "Falta COMANDOS.md"
    assert "____" not in comandos(), "Quedan huecos ____ sin rellenar"


def test_d2_uvicorn_en_desarrollo():
    assert "uv run uvicorn app.main:app --reload" in comandos()
    assert "http://localhost:8000/docs" in comandos()


def test_d3_curl_health():
    assert "curl http://localhost:8000/health" in comandos()


def test_d3_curl_predict():
    lineas = [l for l in linea_que_empieza("curl") if "/predict" in l]
    assert lineas, "Falta el curl de /predict"
    linea = lineas[0]
    assert "-X POST" in linea
    assert "X-API-Key:" in linea
    assert "Content-Type: application/json" in linea
    cuerpo = re.search(r"-d '(.+)'", linea)
    assert cuerpo, "Pasa el cuerpo con -d '...'"
    PatineteEntrada(**json.loads(cuerpo.group(1)))  # el cuerpo debe cumplir el contrato


def test_d4_docker_build():
    assert re.search(r"docker build -t patinetes-api:1\.0 \.", comandos())


def test_d4_docker_run():
    lineas = linea_que_empieza("docker run")
    assert lineas, "Falta el docker run"
    assert "-p 8000:8000" in lineas[0]
    assert "--env-file .env" in lineas[0] or "-e API_KEY" in lineas[0], "La API key se pasa al arrancar"
    assert lineas[0].endswith("patinetes-api:1.0")


def test_d4_url_desplegada():
    assert re.search(r"URL donde queda desplegada la API: http://localhost:8000/health", comandos())
