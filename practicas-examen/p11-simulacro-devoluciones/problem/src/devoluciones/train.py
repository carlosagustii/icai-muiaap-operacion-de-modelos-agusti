"""Entrenamiento del modelo con datos SINTETICOS (HECHO). Uso: uv run entrenar

Guarda el ARTEFACTO en RUTA_ARTEFACTO, una carpeta con dos ficheros:
    model.joblib    el Pipeline de sklearn
    manifest.json   {"version_modelo", "variables", "version_sklearn", "metricas"}
"""
import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from devoluciones.config import (
    FICHERO_MANIFIESTO,
    FICHERO_MODELO,
    RUTA_ARTEFACTO,
    SEMILLA,
    VERSION_MODELO,
)
from devoluciones.data.features import CATEGORICAS, NUMERICAS, VARIABLES

CATEGORIAS = ["ropa", "calzado", "electronica", "hogar"]


def generar_datos(n: int = 3000, semilla: int = SEMILLA) -> tuple[pd.DataFrame, np.ndarray]:
    """Pedidos inventados: la relacion con la devolucion es ficticia."""
    rng = np.random.default_rng(semilla)
    categoria = rng.choice(CATEGORIAS, n, p=[0.4, 0.2, 0.2, 0.2])
    precio = rng.uniform(5, 2000, n)
    dias = rng.integers(1, 31, n)
    primera = rng.random(n) < 0.25
    devoluciones = np.where(primera, 0, rng.integers(0, 51, n))
    valoracion = rng.uniform(1, 5, n)
    talla = rng.random(n) < 0.3
    efecto = np.select([categoria == "ropa", categoria == "calzado"], [0.6, 0.4], -0.4)
    z = (
        -1.2
        + 0.0006 * precio
        + 0.04 * dias
        + 0.05 * devoluciones
        - 0.5 * (valoracion - 3)
        + 0.9 * talla
        + 0.3 * primera
        + efecto
    )
    devuelto = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    datos = pd.DataFrame(
        {
            "precio_eur": precio.round(2),
            "dias_entrega": dias,
            "devoluciones_previas": devoluciones,
            "valoracion_producto": valoracion.round(1),
            "talla_distinta": talla,
            "es_primera_compra": primera,
            "categoria": categoria,
        }
    )
    return datos[VARIABLES], devuelto


def entrenar():
    X, y = generar_datos()
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEMILLA, stratify=y
    )
    modelo = Pipeline(
        [
            (
                "preprocesado",
                ColumnTransformer(
                    [
                        ("num", StandardScaler(), NUMERICAS),
                        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS),
                    ]
                ),
            ),
            ("clasificador", LogisticRegression(max_iter=1000)),
        ]
    )
    modelo.fit(X_train, y_train)
    return modelo, {"f1": round(float(f1_score(y_test, modelo.predict(X_test))), 4)}


def guardar_artefacto(modelo, metricas: dict, carpeta=RUTA_ARTEFACTO) -> Path:
    carpeta = Path(carpeta)
    carpeta.mkdir(parents=True, exist_ok=True)
    joblib.dump(modelo, carpeta / FICHERO_MODELO)
    manifiesto = {
        "version_modelo": VERSION_MODELO,
        "variables": VARIABLES,
        "version_sklearn": sklearn.__version__,
        "metricas": metricas,
    }
    (carpeta / FICHERO_MANIFIESTO).write_text(json.dumps(manifiesto, indent=2), encoding="utf-8")
    return carpeta


def main():
    modelo, metricas = entrenar()
    print("Metricas:", metricas)
    print("Artefacto guardado en", guardar_artefacto(modelo, metricas))


if __name__ == "__main__":
    main()
