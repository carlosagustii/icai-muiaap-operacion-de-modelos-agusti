"""Entrenamiento del modelo con datos SINTETICOS (HECHO). Uso: uv run entrenar

Guarda en RUTA_MODELO un unico joblib con un diccionario (payload):
    {"modelo": Pipeline, "variables": [...], "version": "2.1.0", "medias": {...}}

"medias" son las medias de CON_MEDIA calculadas con los datos de ENTRENAMIENTO.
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

from fraude.config import RUTA_MODELO, SEMILLA, VERSION_MODELO
from fraude.data.preprocesado import CATEGORICAS, CON_MEDIA, NUMERICAS, VARIABLES


def generar_datos(n: int = 4000, semilla: int = SEMILLA) -> tuple[pd.DataFrame, np.ndarray]:
    """Pagos inventados: la relacion con el fraude es ficticia."""
    rng = np.random.default_rng(semilla)
    nuevo = rng.random(n) < 0.2
    importe = rng.gamma(2.0, 150, n).clip(1, 10000)
    hora = rng.integers(0, 24, n)
    pais = rng.choice(["ES", "FR", "PT", "DE", "OTRO"], n, p=[0.6, 0.1, 0.1, 0.1, 0.1])
    canal = rng.choice(["web", "app", "tienda"], n, p=[0.4, 0.35, 0.25])
    intentos = rng.poisson(0.4, n).clip(0, 20)
    distancia = rng.exponential(30, n).clip(0, 20000)
    antiguedad = np.where(nuevo, rng.integers(0, 13, n), rng.integers(0, 241, n))
    madrugada = (hora <= 5).astype(float)
    z = (
        -4.2
        + 0.0025 * importe
        + 1.0 * madrugada
        + 0.9 * (pais == "OTRO")
        + 0.6 * (canal == "web")
        - 0.9 * (canal == "tienda")
        + 0.6 * nuevo
        + 0.7 * intentos
        + 0.012 * distancia
        - 0.006 * antiguedad
    )
    fraude = (rng.random(n) < 1 / (1 + np.exp(-z))).astype(int)
    datos = pd.DataFrame(
        {
            "importe_eur": importe.round(2),
            "hora": hora,
            "es_cliente_nuevo": nuevo,
            "intentos_fallidos_24h": intentos,
            "distancia_km_habitual": distancia.round(1),
            "antiguedad_tarjeta_meses": antiguedad,
            "pais": pais,
            "canal": canal,
        }
    )
    return datos[VARIABLES], fraude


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
            ("clasificador", LogisticRegression(max_iter=1000, class_weight="balanced")),
        ]
    )
    modelo.fit(X_train, y_train)
    medias = {columna: round(float(X_train[columna].mean()), 4) for columna in CON_MEDIA}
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
