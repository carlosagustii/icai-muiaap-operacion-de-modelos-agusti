"""Contratos de entrada y salida del modelo (HECHO: leelo, lo vas a usar en todo)."""
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

MAX_KM_NUEVO = 500


class PatineteEntrada(BaseModel):
    """Estado de un patinete. bateria_pct, temperatura_c y zona pueden venir vacios (None)."""

    model_config = ConfigDict(extra="forbid")

    km_recorridos: float = Field(ge=0, le=20000, description="Kilometros totales")
    edad_meses: int = Field(ge=0, le=60, description="Meses desde que se puso en servicio")
    viajes_ultima_semana: int = Field(ge=0, le=500)
    bateria_pct: float | None = Field(default=None, ge=0, le=100, description="Salud de la bateria")
    temperatura_c: float | None = Field(default=None, ge=-20, le=50, description="Temperatura media")
    zona: Literal["centro", "periferia", "costa"] | None = None

    @field_validator("zona", mode="before")
    @classmethod
    def normalizar_zona(cls, valor):
        if isinstance(valor, str):
            return valor.strip().lower()
        return valor

    @model_validator(mode="after")
    def patinete_nuevo_con_pocos_km(self):
        if self.edad_meses == 0 and self.km_recorridos > MAX_KM_NUEVO:
            raise ValueError("Un patinete nuevo no puede tener mas de 500 km")
        return self


class PrediccionSalida(BaseModel):
    """Respuesta del modelo."""

    model_config = ConfigDict(extra="forbid")

    probabilidad_averia: float = Field(ge=0, le=1)
    nivel: Literal["ok", "revisar", "retirar"]
    version_modelo: str = Field(min_length=1)
