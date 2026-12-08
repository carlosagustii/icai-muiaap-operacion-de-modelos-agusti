# Simulacro final - ¿Es fraudulento este pago?

Operación de Modelos (MUIAAp) · Comillas ICAI · Simulacro de examen (no oficial)

**Duración: 2 h 30 min.** Individual. Puedes consultar la documentación
oficial (uv, Pydantic, pandas, FastAPI, Docker) y tus prácticas anteriores.

> Simulacro preparado con ayuda de IA a partir de la lista de contenidos del
> examen que dio el profesor. No es material oficial.

## Contexto

Un banco quiere decidir, en el momento del pago, si una operación con tarjeta
se acepta, se verifica (SMS al cliente) o se bloquea. El equipo de datos ha
entrenado un modelo (con datos **sintéticos**). Hay datos que no siempre
llegan (los intentos fallidos, la distancia habitual o la antigüedad de la
tarjeta), así que el modelo **tiene que funcionar con valores vacíos**.

Te dan el código de entrenamiento y la estructura de carpetas. Te toca todo lo
demás: el proyecto, los contratos, el preprocesado, la carga del modelo, la API
protegida y el despliegue.

```
curl / Swagger -> POST /predict (X-API-Key) -> FastAPI (D)
                                                  |
   TransaccionEntrada (B1) -> preparar() (C1) -> cargar_modelo() (C2) -> predecir() (C3) -> PrediccionSalida (B2)

Dockerfile + comandos (E)
```

| Bloque | Puntos | Ficheros |
|---|---|---|
| A. Proyecto con uv | 1,5 | `pyproject.toml`, `.gitignore`, `.env.example` |
| B. Contratos Pydantic | 2 | `src/fraude/schemas.py` |
| C. Preprocesado y modelo | 2,5 | `src/fraude/data/preprocesado.py`, `model/cargador.py`, `inference.py` |
| D. API y API key | 3 | `app/config.py`, `dependencies.py`, `security.py`, `routers/*.py`, `main.py` |
| E. uvicorn, curl y Docker | 1 | `Dockerfile`, `COMANDOS.md` |

Son **HECHO** (no se tocan): `src/fraude/config.py`, `src/fraude/train.py`, las
constantes marcadas, `.dockerignore`, `scripts/nota.py` y `tests/`.

---

## Bloque A - Proyecto con uv, desde cero (1,5 puntos)

La carpeta no es todavía un proyecto. **Empieza por aquí**: sin el A no se
pueden ejecutar ni los tests ni la nota.

1. Convierte la carpeta en un proyecto **empaquetado** (layout `src/`) llamado
   `fraude`, sin crear un repositorio git nuevo.
2. Dependencias: `fastapi`, `uvicorn`, `pandas`, `scikit-learn`, `pydantic`,
   `joblib` y `python-dotenv`. De **desarrollo**: `pytest` y `httpx`.
3. El comando `uv run entrenar` debe ejecutar `fraude.train:main` (y no debe
   quedar ningún otro comando que no funcione).
4. **(HECHO, cópialo al final de `pyproject.toml`)**:
   ```toml
   [tool.pytest.ini_options]
   testpaths = ["tests"]
   pythonpath = ["."]
   ```
5. `.gitignore` con, al menos, `.venv/`, `__pycache__/`, `models/` y `.env`.
6. `.env.example` con `API_KEY` y un valor de ejemplo.

Comprueba: `uv run entrenar` genera `models/modelo_fraude.joblib`. Después:

```bash
uv run python scripts/nota.py     # nota orientativa por bloques
```

Tests: `tests/test_a_proyecto.py`.

---

## Bloque B - Contratos Pydantic (2 puntos)

### B1. `TransaccionEntrada`

| Campo | Tipo | Regla |
|---|---|---|
| `importe_eur` | decimal | mayor que 0 y como máximo 10000 |
| `hora` | entero | de 0 a 23 |
| `pais` | `ES`, `FR`, `PT`, `DE` u `OTRO` | se aceptan minúsculas y espacios: `" es "` → `"ES"` |
| `canal` | `web`, `app` o `tienda` | se aceptan mayúsculas y espacios: `" WEB "` → `"web"` |
| `es_cliente_nuevo` | booleano | |
| `intentos_fallidos_24h` | entero **o vacío** | de 0 a 20 |
| `distancia_km_habitual` | decimal **o vacío** | de 0 a 20000 |
| `antiguedad_tarjeta_meses` | entero **o vacío** | de 0 a 240 |

- Los tres campos que pueden ir vacíos **pueden no venir** en la petición
  (valen `None` por defecto). Los demás son obligatorios.
- No se admiten campos que no estén en la tabla.
- Describe al menos `importe_eur` y `hora` con `description=...` (sale en `/docs`).
- **Regla entre campos:** un cliente nuevo no puede tener una tarjeta de más de
  `MAX_MESES_CLIENTE_NUEVO` (12) meses. Mensaje exacto:
  `Un cliente nuevo no puede tener una tarjeta de mas de 12 meses`.
  **Ojo:** si la antigüedad viene vacía, no se puede comprobar la regla y el
  pago es válido.

### B2. `PrediccionSalida`

| Campo | Tipo | Regla |
|---|---|---|
| `probabilidad_fraude` | decimal | entre 0 y 1 |
| `decision` | `aceptar`, `verificar` o `bloquear` | |
| `version_modelo` | texto | no vacío |

Sin campos extra.

Tests: `tests/test_b_contrato.py`.

---

## Bloque C - Preprocesado y modelo (2,5 puntos)

### C1. `preparar(datos, medias)` (`src/fraude/data/preprocesado.py`)

Convierte la entrada en el `DataFrame` que espera el modelo:

1. **Entrada:** un modelo Pydantic, un `dict`, una lista de `dict` o un
   `DataFrame`. Cualquier otra cosa: `TypeError`.
2. Si falta alguna columna de `VARIABLES`: `ValueError` que diga cuáles.
3. Quédate solo con `VARIABLES` y **en ese orden**.
4. Vacíos:
   - columnas de `CON_MEDIA` → `medias[columna]`, la media **del entrenamiento**
     que viene dentro del modelo (nunca la de los datos que llegan);
   - columnas de `CON_VALOR` → su valor (`intentos_fallidos_24h` vacío = 0).
5. No modifiques el `DataFrame` que te pasen.

### C2. `cargar_modelo()` (`src/fraude/model/cargador.py`)

```python
{"modelo": <Pipeline>, "variables": [...], "version": "2.1.0",
 "medias": {"distancia_km_habitual": ..., "antiguedad_tarjeta_meses": ...}}
```

- Se carga **una sola vez** y se reutiliza.
- No existe: `FileNotFoundError` que diga cómo generarlo (`uv run entrenar`).
- No es un diccionario con las cuatro claves, o `variables` no es exactamente
  `VARIABLES`: `ModeloIncompatible`.
- Devuelve un `ModeloCargado` con el modelo, la versión, las variables y las medias.

### C3. Inferencia (`src/fraude/inference.py`)

- `decidir(p)`: `aceptar` si p < 0,4; `verificar` si p < 0,8; `bloquear` en el
  resto. Usa las constantes.
- `predecir(entrada, modelo=None)`: si no recibe modelo, usa `cargar_modelo()`.
  Prepara la fila con `preparar()` y las medias **del modelo**. La probabilidad
  de fraude es la de la clase 1, redondeada a 4 decimales.

Tests: `tests/test_c_preprocesado.py` y `tests/test_c_modelo.py`.

---

## Bloque D - API y API key (3 puntos)

- **D1. `app/config.py`:** carga el `.env`. `obtener_api_key()` lee `API_KEY`
  del entorno **dentro de la función**; vacía o ausente → `None`.
- **D2. `obtener_modelo()` (`app/dependencies.py`):** si el modelo no se puede
  cargar (no existe o es incompatible) → **503** con
  `{"detail": "Modelo no disponible"}`, sin el texto de la excepción.
- **D3. `verificar_api_key()` (`app/security.py`):** cabecera `X-API-Key`. Sin
  clave configurada, sin cabecera o con una clave distinta → **401** con
  `{"detail": "API key incorrecta o ausente"}`. Comparación segura.
- **D4a. `app/routers/health.py`:** router con `tags=["salud"]` y
  `GET /health` → `{"status": "ok"}`, **público**.
- **D4b. `app/routers/predict.py`:** router con `tags=["prediccion"]` en el que
  **todas** las rutas exigen la API key (sin clave válida el modelo **no** se
  carga):
  - `POST /predict`: cuerpo `TransaccionEntrada`, respuesta
    `PrediccionSalida`, modelo con `ModeloDep`;
  - `GET /modelo`: `{"version": ..., "variables": [...], "medias": {...}}`
    del modelo cargado.
- **D4c. `app/main.py`:** registra los dos routers.

Comportamiento esperado: 200 con predicción (también con campos vacíos), 422
si la entrada no cumple el contrato, 405 con un método incorrecto
(`GET /predict`), 401 y 503 como arriba.

Tests: `tests/test_d_api.py`.

---

## Bloque E - uvicorn, curl y Docker (1 punto)

- **E1. `Dockerfile`:** viene guiado. Cada `TODO` es **una** instrucción y
  están en orden.
- **E2-E5. `COMANDOS.md`:** completa los huecos `____`. El cuerpo del `curl` a
  `/predict` tiene que cumplir el contrato (el test lo valida) y la API key del
  `docker run` se pasa **al arrancar**, desde `.env`.

Tests: `tests/test_e_despliegue.py` (comprueban el texto; no construyen nada).

---

## Comprobación final

```bash
uv run python scripts/nota.py
cp .env.example .env
uv run uvicorn app.main:app --reload
```

En `http://localhost:8000/docs` (botón **Authorize**) prueba: un pago normal;
uno con `pais: " fr "`; uno sin `distancia_km_habitual`; un cliente nuevo con
una tarjeta de 30 meses (422); `GET /modelo`. Si tienes Docker Desktop, prueba
también tus comandos de `docker build` y `docker run`.

## Normas

- No modifiques los tests ni los ficheros **HECHO**.
- La nota de `scripts/nota.py` es orientativa: también cuenta que el código
  sea claro y que la API funcione arrancada.
- Entrega: sin `.venv/`, `models/` ni `.env`.

## Orden recomendado

A (15') → B (30') → C1 (25') → C2-C3 (20') → D1-D3 (20') → D4 (20') → E (15') →
comprobación (5'). Si te atascas en C1 o C2, sigue: los tests de la API usan un
modelo falso.
