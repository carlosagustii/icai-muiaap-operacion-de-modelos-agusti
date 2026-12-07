"""Entrenamiento del modelo con datos SINTETICOS (HECHO). Uso: uv run entrenar

Guarda en RUTA_MODELO un unico joblib con un diccionario (payload):
    {"modelo": Pipeline, "variables": [...], "version": "1.0.0", "medias": {...}}

"medias" son las medias de las columnas que pueden venir vacias, calculadas con
los datos de ENTRENAMIENTO: en inferencia los nulos se rellenan con ellas.
"""
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from patinetes.config import RUTA_MODELO, SEMILLA, VERSION_MODELO
from patinetes.data.preprocesado import CATEGORICAS, NUMERICAS, OPCIONALES, VARIABLES


def generar_datos(n: int = 3000, semilla: int = SEMILLA) -> tuple[pd.DataFrame, np.ndarray]:
    """Patinetes inventados: la relacion con la averia es ficticia."""
    rng = np.random.default_rng(semilla)
    edad = rng.integers(0, 61, n)
    km = np.where(edad == 0, rng.uniform(0, 500, n), rng.uniform(0, 20000, n))
    viajes = rng.integers(0, 501, n)
    bateria = rng.uniform(20, 100, n)
    temperatura = rng.uniform(-5, 40, n)
    zona = rng.choice(["centro", "periferia", "costa"], n, p=[0.5, 0.3, 0.2])
    efecto = np.select([zona == "costa", zona == "centro"], [0.7, 0.2], 0.0)
    z = (
        -3.0
        + 0.00012 * km
        + 0.03 * edad
        + 0.004 * viajes
        - 0.025 * (bateria - 60)
        + 0.03 * np.abs(temperatura - 20)
        + efecto
    )
    averia = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    datos = pd.DataFrame(
        {
            "km_recorridos": km.round(1),
            "edad_meses": edad,
            "viajes_ultima_semana": viajes,
            "bateria_pct": bateria.round(1),
            "temperatura_c": temperatura.round(1),
            "zona": zona,
        }
    )
    return datos[VARIABLES], averia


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
    medias = {columna: round(float(X_train[columna].mean()), 4) for columna in OPCIONALES}
    return modelo, medias, {"f1": round(float(f1_score(y_test, modelo.predict(X_test))), 4)}


def guardar(modelo, medias: dict, ruta=RUTA_MODELO) -> Path:
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(
        {"modelo": modelo, "variables": VARIABLES, "version": VERSION_MODELO, "medias": medias},
        ruta,
    )
    return ruta


def main():
    modelo, medias, metricas = entrenar()
    print("Metricas:", metricas)
    print("Medias de entrenamiento:", medias)
    print("Modelo guardado en", guardar(modelo, medias))


if __name__ == "__main__":
    main()
