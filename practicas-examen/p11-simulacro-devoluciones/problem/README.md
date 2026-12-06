# devoluciones

Riesgo de devolucion de pedidos online: modelo, API FastAPI, frontend Streamlit e imagen Docker.

```
pyproject.toml, .gitignore, .env.example      proyecto y entorno            (A)
src/devoluciones/
  config.py           rutas y version                                       (HECHO)
  data/features.py    variables y preparar_fila()                           (HECHO)
  train.py            entrenamiento y guardado del artefacto                (HECHO)
  schemas.py          PedidoEntrada y PrediccionSalida                      (B1, B2)
  model/artefacto.py  Manifiesto y cargar_artefacto()                       (B3)
  inference.py        clasificar_riesgo() y predecir()                      (B4)
app/
  main.py, config.py, routers/health.py                                     (HECHO)
  dependencies.py     obtener_artefacto() con 503                           (C1)
  security.py         verificar_api_key()                                   (C2)
  routers/predict.py  POST /predict y GET /modelo                           (C3)
frontend/
  app.py              interfaz Streamlit                                    (HECHO, no tocar)
  cliente_api.py      cliente HTTP de la API                                (C4)
Dockerfile, .dockerignore, COMANDOS_DOCKER.md  imagen de la API             (D)
tests/                test_a_*, test_b_*, test_c_*, test_d_*                (HECHO, no tocar)
scripts/nota.py       nota orientativa por bloques                          (HECHO)
```
