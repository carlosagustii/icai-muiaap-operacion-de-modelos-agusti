"""GET /health (C4a, publico)."""
from fastapi import APIRouter

# TODO C4a: router con tags=["salud"] y GET /health -> {"status": "ok"}

router_salud = APIRouter(tags= ["salud"])

@router_salud.get("/health")
def salud():
    return {"status": "ok"}
