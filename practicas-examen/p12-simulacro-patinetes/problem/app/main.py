"""Punto de entrada de la API (C4c).

Arranque, desde la raiz del proyecto:  uv run uvicorn app.main:app --reload
"""
from fastapi import FastAPI

from app.routers import health, predict

app = FastAPI(
    title="API de riesgo de averia de patinetes",
    description="Predice si un patinete de alquiler se averiara pronto (datos sinteticos).",
    version="1.0.0",
)

# TODO C4c: registra los dos routers
app.include_router(health.router_salud)
app.include_router(predict.router_predict)

