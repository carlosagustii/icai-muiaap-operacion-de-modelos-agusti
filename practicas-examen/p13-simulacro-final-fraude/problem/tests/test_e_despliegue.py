"""Bloque E - uvicorn, curl y Docker (NO MODIFICAR). Comprueba el texto, no ejecuta nada."""
import json
import re

import pytest

from fraude.config import RAIZ
from fraude.schemas import TransaccionEntrada

# --- E1: Dockerfile ----------------------------------------------------------------------


def instrucciones():
    texto = (RAIZ / "Dockerfile").read_text(encoding="utf-8").replace("\\\n", " ")
    return [l.strip() for l in texto.splitlines() if l.strip() and not l.strip().startswith("#")]


def primera(predicado, mensaje):
    for indice, linea in enumerate(instrucciones()):
        if predicado(linea):
            return indice
    pytest.fail(mensaje)


def copia_codigo():
    return primera(lambda l: re.fullmatch(r"COPY \. (\.|/app/?)", l) is not None, "Falta copiar el codigo: COPY . .")


def test_e1_base_y_directorio():
    lineas = instrucciones()
    assert re.match(r"FROM python:3\.1\d-slim", lineas[0])
    assert any("astral-sh/uv" in l for l in lineas), "No borres la linea que trae uv"
    assert "WORKDIR /app" in lineas


def test_e1_instala_dependencias_despues_de_copiar():
    sync = primera(
        lambda l: l.startswith("RUN") and "uv sync" in l and "--no-install-project" not in l, "Falta RUN uv sync"
    )
    linea = instrucciones()[sync]
    assert "--frozen" in linea, "Instala exactamente lo del uv.lock (--frozen)"
    assert "--no-dev" in linea, "En la imagen no van las dependencias de desarrollo (--no-dev)"
    assert sync > copia_codigo(), "El proyecto es un paquete: uv sync va despues de copiar el codigo"


def test_e1_entrena_dentro_de_la_imagen():
    entrena = primera(lambda l: l.startswith("RUN") and "entrenar" in l, "Falta generar el modelo (entrenar)")
    sync = primera(lambda l: l.startswith("RUN") and "uv sync" in l, "Falta RUN uv sync")
    assert entrena > sync, "Entrena despues de instalar las dependencias"


def test_e1_expone_el_puerto():
    assert "EXPOSE 8000" in instrucciones()


def test_e1_cmd():
    ultima = instrucciones()[-1]
    assert ultima.startswith("CMD"), "La ultima instruccion debe ser el CMD"
    assert '"uv"' in ultima and '"run"' in ultima, "uvicorn esta en el entorno de uv: arrancalo con uv run"
    for pieza in ["uvicorn", "app.main:app", "0.0.0.0", "8000"]:
        assert pieza in ultima, f"Falta {pieza} en el CMD"
    assert "--reload" not in ultima, "--reload es solo para desarrollo"


# --- E2-E5: COMANDOS.md ---------------------------------------------------------------------


def comandos():
    return (RAIZ / "COMANDOS.md").read_text(encoding="utf-8")


def lineas_que_empiezan(prefijo):
    return [l.strip() for l in comandos().splitlines() if l.strip().startswith(prefijo)]


def test_e_sin_huecos():
    assert "____" not in comandos(), "Quedan huecos ____ sin rellenar"


def test_e2_uvicorn():
    assert "uv run uvicorn app.main:app --reload" in comandos()


def test_e3_curl_health():
    assert "curl http://localhost:8000/health" in comandos()


def test_e3_curl_predict():
    lineas = [l for l in lineas_que_empiezan("curl") if "/predict" in l]
    assert lineas, "Falta el curl de /predict"
    linea = lineas[0]
    assert "-X POST" in linea and "http://localhost:8000/predict" in linea
    assert '-H "Content-Type: application/json"' in linea
    assert re.search(r'-H "X-API-Key: [^"]+"', linea), "Falta la cabecera X-API-Key con una clave"
    cuerpo = re.search(r"-d '(.+)'", linea)
    assert cuerpo, "Pasa el cuerpo con -d '...'"
    TransaccionEntrada(**json.loads(cuerpo.group(1)))  # el cuerpo debe cumplir el contrato


def test_e4_docker_build():
    assert "docker build -t fraude-api:2.1 ." in comandos()


def test_e4_docker_run():
    lineas = lineas_que_empiezan("docker run")
    assert lineas, "Falta el docker run"
    assert "-p 8000:8000" in lineas[0]
    assert "--env-file .env" in lineas[0], "La API key se pasa al arrancar, desde .env"
    assert lineas[0].endswith("fraude-api:2.1")


def test_e5_urls():
    assert "Health: http://localhost:8000/health" in comandos()
    assert "Documentacion: http://localhost:8000/docs" in comandos()
