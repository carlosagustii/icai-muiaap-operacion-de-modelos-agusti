# Imagen de la API (bloque D1)
FROM python:3.12-slim
# (HECHO) trae el binario de uv desde su imagen oficial
COPY --from=ghcr.io/astral-sh/uv:0.8 /uv /bin/

# TODO D1: completa el Dockerfile (detalle en el enunciado)
WORKDIR /app

COPY pyproject.toml uv.lock ./

RUN uv run entrenar 

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
