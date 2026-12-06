# Imagen de la API (bloque D)
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.8 /uv /bin/
WORKDIR /app

# (HECHO) Primero SOLO las dependencias: esta capa se reutiliza mientras no cambien
# pyproject.toml ni uv.lock. --no-install-project: el codigo del proyecto aun no esta copiado.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

# TODO D1a: copia el resto del proyecto (lo que no excluya .dockerignore)

# TODO D1b: instala tambien el propio proyecto (como la linea de arriba, pero ya sin --no-install-project)

# TODO D1c: models/ no esta en el repo: genera el artefacto dentro de la imagen

# TODO D1d: documenta el puerto en el que escucha la API

# TODO D1e: arranca uvicorn con app.main:app, escuchando en todas las interfaces y en el puerto 8000
