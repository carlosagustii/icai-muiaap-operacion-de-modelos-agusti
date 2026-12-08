"""Punto de entrada de la API (D4c).

Arranque, desde la raiz del proyecto:  uv run uvicorn app.main:app --reload
"""
from fastapi import FastAPI

from app.routers import health, predict

app = FastAPI(
    title="API de riesgo de fraude en pagos",
    description="Predice si un pago con tarjeta es fraudulento (datos sinteticos).",
    version="2.1.0",
)

# TODO D4c: registra los dos routers
