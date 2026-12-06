"""Configuracion del modelo (HECHO). La carpeta del artefacto se puede cambiar con MODEL_DIR."""
import os
from pathlib import Path

# src/devoluciones/config.py -> parents[2] es la raiz del proyecto
RAIZ = Path(__file__).resolve().parents[2]
RUTA_ARTEFACTO = Path(os.environ.get("MODEL_DIR", RAIZ / "models" / "devoluciones"))
FICHERO_MODELO = "model.joblib"
FICHERO_MANIFIESTO = "manifest.json"
VERSION_MODELO = "1.0.0"
SEMILLA = 11
