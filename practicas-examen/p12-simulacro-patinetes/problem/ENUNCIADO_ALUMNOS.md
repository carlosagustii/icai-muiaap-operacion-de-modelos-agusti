# Simulacro 3 - ¿Se va a averiar este patinete?

Operación de Modelos (MUIAAp) · Comillas ICAI · Simulacro de práctica (no oficial)

Duración: **2 horas**, individual. Puedes consultar la documentación oficial
(uv, Pydantic, FastAPI, pandas, Docker) y tus prácticas anteriores.

> Simulacro de preparación preparado con ayuda de IA a partir de la lista de
> contenidos del examen que dio el profesor. No es material oficial.
> **El contrato Pydantic viene hecho:** léelo, porque lo usas en todo.

## Contexto

Una empresa de patinetes eléctricos de alquiler quiere retirar a tiempo los
que tienen muchas probabilidades de averiarse. El equipo de datos ha entrenado
un modelo (con datos **sintéticos**). Algunos patinetes no informan de la
batería, la temperatura o la zona, así que **llegan valores vacíos** que hay
que rellenar antes de predecir. A ti te toca crear el proyecto desde cero,
escribir el preprocesado y la carga del modelo, exponerlo como API protegida
con API key y dejarlo listo para Docker.

```
curl / Swagger  ->  POST /predict (X-API-Key)  ->  FastAPI (C)
                                                       |
   PatineteEntrada (HECHO) -> preparar() (B1) -> cargar_modelo() (B2) -> predecir() (B3) -> PrediccionSalida (HECHO)

uvicorn / curl / Dockerfile / URL  (D)
```

## Bloque A - Proyecto con uv, desde cero (2 puntos)

La carpeta trae el código, pero **no es todavía un proyecto**: no hay
`pyproject.toml`, ni entorno, ni `.gitignore`. Hasta que no hagas el A no
podrás ejecutar los tests, así que **empieza por aquí**.

**A1. Crea el proyecto como paquete** (layout `src/`) llamado `patinetes`,
**en esta misma carpeta**:

```bash
uv init --package --vcs none --name patinetes .
```

> **`--vcs none` es importante:** sin él, `uv init` crea una carpeta `.git` y
> tendrías un repositorio dentro de tu repositorio. `uv init` **no** borra los
> ficheros que ya existen.

- Dependencias del proyecto: `fastapi`, `uvicorn`, `pandas`, `scikit-learn`,
  `pydantic`, `joblib` y `python-dotenv`.
- Dependencias **de desarrollo**: `pytest` y `httpx` (lo usa el `TestClient`).
- `uv init` crea un comando `patinetes = "patinetes:main"` que no sirve:
  sustitúyelo por `uv run entrenar`, que ejecuta `patinetes.train:main`.
- **(HECHO, cópialo)** Añade al final de `pyproject.toml` esta configuración,
  para que pytest encuentre la carpeta `app/`:

```toml
[tool.pytest.ini_options]
testpaths = ["tests"]
pythonpath = ["."]
```

Comprueba: `uv run entrenar` genera `models/modelo_patinetes.joblib`.

**A2. Qué se versiona y qué no:**

- crea `.gitignore` con, al menos, `.venv/`, `__pycache__/`, `models/` y `.env`;
- crea `.env.example` con `API_KEY` y un valor de ejemplo (nunca una clave real).

Tests: `tests/test_a_proyecto.py`.

## El contrato (HECHO): `src/patinetes/schemas.py`

`PatineteEntrada`:

| Campo | Tipo | Regla |
|---|---|---|
| `km_recorridos` | decimal | de 0 a 20000 |
| `edad_meses` | entero | de 0 a 60 |
| `viajes_ultima_semana` | entero | de 0 a 500 |
| `bateria_pct` | decimal **o vacío** | de 0 a 100 |
| `temperatura_c` | decimal **o vacío** | de -20 a 50 |
| `zona` | `centro`, `periferia`, `costa` **o vacío** | normalizada (`" COSTA "` → `"costa"`) |

Sin campos extra, y con una regla entre campos: un patinete con `edad_meses = 0`
no puede tener más de 500 km.

`PrediccionSalida`: `probabilidad_averia` (0 a 1), `nivel` (`ok`, `revisar` o
`retirar`) y `version_modelo`.

## Bloque B - Preprocesado y modelo (3 puntos)

### B1. Preprocesado (`src/patinetes/data/preprocesado.py`)

**B1a. `a_dataframe(datos)`:** convierte la entrada en un `DataFrame` con una
fila por patinete. Debe aceptar:

| Entrada | Ejemplo |
|---|---|
| un modelo Pydantic | `PatineteEntrada(...)` → 1 fila |
| un `dict` | `{"km_recorridos": 3200, ...}` → 1 fila |
| una lista de `dict` **o** de modelos Pydantic | → una fila por elemento |
| un `DataFrame` | → **una copia** (no devuelvas el mismo objeto) |

Cualquier otra cosa: `TypeError`.

**B1b. `preparar(datos, medias)`:**

1. Convierte con `a_dataframe()`.
2. Si falta alguna columna de `VARIABLES`: `ValueError` que diga **cuáles**.
3. Quédate solo con `VARIABLES` **y en ese orden** (sobran columnas como un
   `id_patinete`).
4. Rellena los vacíos:
   - las columnas de `OPCIONALES` con **`medias[columna]`**. Son las medias **del
     entrenamiento**: vienen dentro del modelo. **Nunca** con la media de los
     datos que te llegan;
   - `zona` vacía con `ZONA_DESCONOCIDA`.
5. No modifiques el `DataFrame` que te pasen.

### B2. `cargar_modelo()` (`src/patinetes/model/cargador.py`)

El modelo es **un solo `joblib` con un diccionario**:

```python
{"modelo": <Pipeline>, "variables": [...], "version": "1.0.0",
 "medias": {"bateria_pct": 60.18, "temperatura_c": 17.73}}
```

- Se carga **una sola vez** y se reutiliza.
- Si el fichero no existe: `FileNotFoundError` que diga cómo generarlo
  (`uv run entrenar`).
- Si no es un diccionario con las cuatro claves, o sus `variables` no son
  exactamente `VARIABLES`: `ModeloIncompatible`.
- Devuelve un `ModeloCargado` (ya definido).

### B3. Inferencia (`src/patinetes/inference.py`)

- `clasificar_nivel(p)`: `ok` si p < 0,3; `revisar` si p < 0,7; `retirar` en el
  resto. Usa las constantes.
- `predecir(entrada, modelo=None)`: si no recibe `modelo`, usa
  `cargar_modelo()`. Prepara la fila con `preparar()` y **las medias del
  modelo**. La probabilidad es `predict_proba(fila)[0][1]` (fila 0, clase
  positiva = avería), redondeada a 4 decimales.

Tests: `tests/test_b_preprocesado.py` y `tests/test_b_modelo.py`.

## Bloque C - API y API key (3,5 puntos)

**C1. `app/config.py`:** carga el `.env` y escribe `obtener_api_key()`, que lee
`API_KEY` del entorno **dentro de la función** (no al importar). Si no existe o
está vacía, devuelve `None`.

**C2. `obtener_modelo()` (`app/dependencies.py`):** si el modelo no se puede
cargar (no existe o es incompatible), responde **503** con
`{"detail": "Modelo no disponible"}`, sin el texto de la excepción.

**C3. `verificar_api_key()` (`app/security.py`):** la cabecera `X-API-Key` debe
coincidir con la clave. Si no hay clave configurada, si falta la cabecera o si
no coincide: **401** con `{"detail": "API key incorrecta o ausente"}`. Compara
con `secrets.compare_digest`.

**C4. Rutas y app:**

- **C4a. `app/routers/health.py`:** un `APIRouter` con `tags=["salud"]` y
  `GET /health` → `{"status": "ok"}`. Es **público**.
- **C4b. `app/routers/predict.py`:** un `APIRouter` con `tags=["prediccion"]`
  en el que **todas** las rutas exigen la API key. `POST /predict`: cuerpo
  `PatineteEntrada`, respuesta `PrediccionSalida` y modelo con `ModeloDep`. Sin
  una clave válida, el modelo **no** debe llegar a cargarse.
- **C4c. `app/main.py`:** registra los dos routers en `app`.

La API debe responder: 200 con una predicción; 422 si la entrada no cumple el
contrato (lo hace FastAPI solo); 405 si se usa un método incorrecto (por
ejemplo, `GET /predict`); 401 y 503 como arriba. Con valores vacíos también
tiene que predecir (los rellena tu `preparar()`).

Tests: `tests/test_c_api.py`.

## Bloque D - uvicorn, curl y Docker (1,5 puntos)

### D1. `Dockerfile` de la API

Viene hecha la imagen base y la línea que trae `uv`. Complétalo:

1. directorio de trabajo `/app`;
2. copia `pyproject.toml` y `uv.lock`;
3. instala las dependencias **exactas del lock** y **sin las de desarrollo**;
4. copia el código;
5. genera el modelo dentro de la imagen (`models/` no está en el repo);
6. documenta el puerto 8000;
7. arranca `uvicorn` con `app.main:app` en `0.0.0.0:8000` (**sin** `--reload`).

> **Trampa:** el proyecto es un *paquete*, así que `uv sync` necesita que el
> código (`src/`) ya esté copiado para instalarlo. O sincronizas **después**
> de copiar el código, o haces la primera instalación con
> `--no-install-project` (solo dependencias, aprovecha la caché) y otra
> después de copiar el código. Los tests aceptan las dos formas.

El `.dockerignore` viene hecho: impide copiar tu `.venv` (no sirve en Linux),
el `.env` y `models/` a la imagen.

### D2-D4. `COMANDOS.md`

Rellena los huecos `____`:

- **D2.** El comando para arrancar la API en local con recarga automática, y la
  URL de la documentación interactiva.
- **D3.** Dos `curl`: uno a `/health` y un `POST` a `/predict` con
  `Content-Type: application/json`, la cabecera `X-API-Key` y un cuerpo
  (`-d '{...}'`) **que cumpla el contrato** (el test lo valida).
- **D4.** El `docker build` con la etiqueta `patinetes-api:1.0`, el
  `docker run` que publica el puerto 8000 y pasa la API key al arrancar (desde
  `.env`), y la **URL donde queda desplegada la API** (la de `/health`).

Tests: `tests/test_d_despliegue.py` (comprueban el texto, no ejecutan nada).

## Comprobación final

```bash
uv run python scripts/nota.py
cp .env.example .env
uv run uvicorn app.main:app --reload
```

Prueba los dos `curl` de tu `COMANDOS.md` en otra terminal (en PowerShell,
`curl.exe`), y en `http://localhost:8000/docs` prueba un patinete sin batería ni
zona. Con Docker Desktop arrancado, prueba también tu `docker build` y tu
`docker run`.

## Normas

- No modifiques los tests ni los ficheros marcados como **HECHO**.
- La nota de `scripts/nota.py` es orientativa.
- Entrega: sin `.venv/`, `models/` ni `.env`.

## Orden recomendado

A (15 min) → B1 (25 min) → B2-B3 (20 min) → C1-C3 (20 min) → C4 (15 min) →
D (20 min) → comprobación final (5 min).
