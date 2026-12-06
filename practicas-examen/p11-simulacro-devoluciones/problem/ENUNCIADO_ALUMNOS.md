# Simulacro 2 - ¿Devolverá el cliente este pedido?

Operación de Modelos (MUIAAp) · Comillas ICAI · Simulacro de práctica (no oficial)

Duración: **2 h 30 min**, individual. Puedes consultar la documentación oficial
(uv, Pydantic, FastAPI, httpx, Streamlit, Docker) y tus prácticas anteriores.

> Simulacro de preparación preparado con ayuda de IA a partir de las prácticas
> P1-P10 y de las demos de Docker de la semana 11. No es material oficial de la
> asignatura.

## Contexto

Una tienda online quiere saber, en el momento de la compra, si un pedido tiene
muchas probabilidades de acabar **devuelto**, para revisar tallas o mostrar
avisos. El equipo de datos ha entrenado un modelo (con datos **sintéticos**) y
lo guarda como un **artefacto con manifiesto**. Otro equipo ha hecho la
interfaz en Streamlit. A ti te toca dejar el proyecto bien configurado,
escribir el contrato y la carga del artefacto, exponerlo como API protegida,
conectar la interfaz y **empaquetar la API en una imagen Docker**.

```
Streamlit (HECHO)  ->  cliente_api.py (C4)  ->  POST /predict  ->  FastAPI (C1-C3)
                                                X-API-Key            |
                                                                     v
            PedidoEntrada (B1) -> cargar_artefacto (B3) -> predecir (B4) -> PrediccionSalida (B2)
                                       |
                          models/devoluciones/manifest.json + model.joblib

Dockerfile (D1) + .dockerignore (D2) + COMANDOS_DOCKER.md (D3)  ->  la API en un contenedor
```

Es un dominio **nuevo**, pero todo lo que necesitas lo has practicado en
P1-P10 y en la semana 11. Los `TODO` del código son escuetos: el detalle está
en este enunciado.

## Arranque

```bash
uv sync
uv run python -m devoluciones.train   # entrena y guarda models/devoluciones/
uv run pytest                          # al empezar: casi todo en rojo
uv run python scripts/nota.py          # nota orientativa por bloques
```

`models/` no está en el repositorio: los tests generan el artefacto si falta.

## Bloque A - Proyecto y entorno (1,5 puntos)

**A1. `pyproject.toml`** tiene tres problemas. Arréglalos con comandos de `uv`
siempre que sea posible:

- falta el servidor ASGI para poder arrancar la API con `uv run uvicorn ...`;
- `pytest` y `ruff` están declarados como dependencias del proyecto, pero solo
  se usan para desarrollar (van en el grupo `dev`);
- no existe el comando `uv run entrenar`, que debe ejecutar `devoluciones.train:main`.

**A2. Qué se versiona y qué no:**

- `.gitignore` debe excluir también el artefacto generado (`models/`) y el
  fichero de secretos (`.env`);
- crea `.env.example` con las dos variables que usa el proyecto, `API_KEY` y
  `API_URL`, con valores de ejemplo (nunca una clave real).

Tests: `tests/test_a_proyecto.py`.

## Bloque B - Contrato y modelo (3,5 puntos)

### B1. `PedidoEntrada` (`src/devoluciones/schemas.py`)

| Campo | Tipo | Regla |
|---|---|---|
| `precio_eur` | decimal | mayor que 0 y como máximo 2000 |
| `categoria` | texto | `ropa`, `calzado`, `electronica` u `hogar`; se aceptan mayúsculas y espacios (`" ROPA "` → `"ropa"`) |
| `dias_entrega` | entero | de 1 a 30 |
| `talla_distinta` | booleano | |
| `devoluciones_previas` | entero | de 0 a 50 |
| `valoracion_producto` | decimal | de 1 a 5 |
| `es_primera_compra` | booleano | |

- No se admiten campos que no estén en la tabla.
- **Regla entre campos:** si es la primera compra del cliente, no puede tener
  devoluciones previas. Mensaje:
  `Un cliente en su primera compra no puede tener devoluciones previas`.

### B2. `PrediccionSalida`

| Campo | Tipo | Regla |
|---|---|---|
| `probabilidad_devolucion` | decimal | entre 0 y 1 |
| `riesgo` | texto | `bajo`, `medio` o `alto` |
| `version_modelo` | texto | no vacío |

Sin campos extra.

### B3. Artefacto (`src/devoluciones/model/artefacto.py`)

El modelo **no** es un `joblib` suelto: es una **carpeta** (la crea `train.py`, ya hecho):

```
models/devoluciones/
  model.joblib      el Pipeline de sklearn
  manifest.json     qué es este modelo
```

```json
{
  "version_modelo": "1.0.0",
  "variables": ["precio_eur", "dias_entrega", "...", "categoria"],
  "version_sklearn": "1.7.2",
  "metricas": {"f1": 0.8577}
}
```

**B3a. `Manifiesto`** (Pydantic), sin campos extra:

| Campo | Tipo | Regla |
|---|---|---|
| `version_modelo` | texto | no vacío |
| `variables` | lista de textos | al menos una |
| `version_sklearn` | texto | no vacío |
| `metricas` | diccionario texto → decimal | |

**B3b. `cargar_artefacto(carpeta=RUTA_ARTEFACTO)`:**

- Se carga **una sola vez** y se reutiliza.
- Si falta `manifest.json` o `model.joblib`: `FileNotFoundError` con un
  mensaje que diga cómo generarlo (`uv run entrenar`).
- Lee el manifiesto y valídalo con `Manifiesto`. Si no valida (JSON roto,
  campos que faltan…) o sus `variables` no son exactamente `VARIABLES` (mismo
  orden): `ModeloIncompatible`.
- **El manifiesto se comprueba ANTES de abrir `model.joblib`**: si el
  manifiesto no cuadra, el binario ni se toca (hay un test que lo comprueba con
  un `model.joblib` que no es un joblib).
- Devuelve un `Artefacto` (ya definido) con el modelo y el manifiesto.

### B4. Inferencia (`src/devoluciones/inference.py`)

- `clasificar_riesgo(p)`: `bajo` si p < 0,3; `medio` si p < 0,6; `alto` en el
  resto. Usa las constantes.
- `predecir(entrada, artefacto=None)`: si no recibe `artefacto`, usa
  `cargar_artefacto()`. La probabilidad de devolución es
  `predict_proba(fila)[0][1]`, redondeada a 4 decimales. La fila se construye
  con `preparar_fila()` (ya hecha). La **versión del modelo sale del manifiesto**.

Tests: `tests/test_b_contrato.py` y `tests/test_b_artefacto.py`.

## Bloque C - API e integración (3,5 puntos)

### C1. `obtener_artefacto()` (`app/dependencies.py`)

Si el artefacto no se puede cargar (no existe o es incompatible), responde
**503** con `{"detail": "Modelo no disponible"}`. Nunca incluyas el texto de
la excepción (puede llevar rutas internas).

### C2. `verificar_api_key()` (`app/security.py`)

La cabecera `X-API-Key` debe coincidir con `API_KEY` (la lee
`app/config.obtener_api_key()`, ya hecha). Si no hay clave configurada, si
falta la cabecera o si no coincide: **401** con
`{"detail": "API key incorrecta o ausente"}`. Usa una comparación segura.

### C3. Rutas (`app/routers/predict.py`)

- **C3a.** Todas las rutas del router exigen la API key; `/health` (ya hecho)
  sigue siendo público. Sin una clave válida, el artefacto **no** debe llegar a
  cargarse.
- **C3b. `POST /predict`:** cuerpo `PedidoEntrada`, respuesta
  `PrediccionSalida` y artefacto recibido con `ArtefactoDep`. Pon un `summary`
  y documenta los códigos 401 y 503 en `responses`.
- **C3c. `GET /modelo`:** devuelve `{"version_modelo": ..., "metricas": ...}`
  leídos del manifiesto del artefacto. También documenta 401 y 503.

### C4. Cliente del frontend (`frontend/cliente_api.py`)

`frontend/app.py` está hecho y **no se toca**: llama a
`cliente_api.consultar(valores)` y espera una `Respuesta`.

- `crear_cliente()`: `httpx.Client` con `base_url=API_URL`, la cabecera
  `X-API-Key` con `API_KEY` y `timeout=TIMEOUT_SEGUNDOS`.
- `consultar(valores, cliente=None)`: `POST /predict` con los valores en JSON.
  Si no recibe cliente, crea uno y lo cierra al terminar.

| Resultado | `Respuesta` |
|---|---|
| `200` | `ok=True`, `prediccion` validada con `PrediccionSalida` |
| `422` | `traducir_errores(json["detail"])` (ya hecha) |
| `401` | `MENSAJE_NO_AUTORIZADO` |
| `503` | `MENSAJE_MODELO_NO_DISPONIBLE` |
| La API no responde (`httpx.RequestError`) | `MENSAJE_API_NO_DISPONIBLE` |
| Cualquier otra cosa (500, un 200 con JSON inválido...) | `MENSAJE_ERROR_INESPERADO` |

Tests: `tests/test_c_api.py` y `tests/test_c_frontend.py`.

## Bloque D - Docker (1,5 puntos)

Las líneas que son siempre iguales vienen hechas. Completa el resto.

### D1. `Dockerfile` de la API

Ya vienen: la imagen base, el binario de `uv`, `WORKDIR /app` y la instalación
**solo de las dependencias** (`COPY pyproject.toml uv.lock ./` +
`RUN uv sync --frozen --no-install-project --no-dev`). Completa, en este orden:

- **D1a.** Copia el resto del proyecto.
- **D1b.** Instala también el propio proyecto (`uv sync` ya **sin**
  `--no-install-project`).
- **D1c.** `models/` no está en el repositorio (ni en la imagen, por el
  `.dockerignore`): genera el artefacto **dentro de la imagen** con el comando
  del bloque A.
- **D1d.** Documenta que el contenedor escucha en el puerto 8000.
- **D1e.** Arranca `uvicorn` con `app.main:app`, escuchando en `0.0.0.0` y en
  el puerto 8000 (forma *exec*: `CMD ["...", "..."]`).

> El `uv.lock` tiene que estar al día con el `pyproject.toml`
> (`--frozen` no resuelve nada nuevo). Si has usado `uv add`/`uv remove` en el
> bloque A, ya lo está.

### D2. `.dockerignore`

Créalo y excluye, como mínimo, `.venv/` (la del PC no sirve en el contenedor),
`.env` (los secretos **no** van dentro de la imagen) y `models/`.

### D3. `COMANDOS_DOCKER.md`

Rellena los huecos `____`: el `docker build` con la etiqueta
`devoluciones-api:1.0`, el `docker run` que publica el puerto 8000 y pasa la
API key al arrancar (desde `.env`), y las tres preguntas cortas.

Tests: `tests/test_d_docker.py` (comprueban el texto de los ficheros; no
construyen la imagen).

## Comprobación final

```bash
uv run python scripts/nota.py
cp .env.example .env
uv run uvicorn app.main:app --reload       # terminal 1
uv run streamlit run frontend/app.py       # terminal 2
```

Prueba en el navegador un pedido normal, una primera compra con devoluciones
previas y uno con la API apagada. Abre `http://localhost:8000/docs` y prueba
`GET /modelo` con el botón **Authorize** (o la cabecera `X-API-Key`).

Si tienes Docker Desktop arrancado, prueba también la imagen:

```bash
docker build -t devoluciones-api:1.0 .
docker run -d --name devoluciones -p 8000:8000 --env-file .env devoluciones-api:1.0
# http://localhost:8000/docs
docker stop devoluciones && docker rm devoluciones
```

## Normas

- No modifiques los tests, `frontend/app.py` ni los ficheros marcados como
  **HECHO**.
- La nota de `scripts/nota.py` es **orientativa**: en un examen real también se
  valora la claridad del código y que la aplicación funcione arrancada.
- Entrega: repositorio con el proyecto, sin `.venv/`, `models/` ni `.env`.

## Orden recomendado

A (15 min) → B1-B2 (25 min) → B3 (25 min) → B4 (10 min) → C1-C3 (35 min) →
C4 (20 min) → D (15 min) → comprobación final (5 min).

El bloque A es independiente. El C **usa** lo que hagas en el B (los schemas y
`predecir()`), así que conviene terminar B1, B2 y B4 antes de la API. Si te
atascas en B3, puedes seguir: los tests de la API inyectan un artefacto falso.
El bloque D solo depende del A (el comando `entrenar` y el `uv.lock`).
