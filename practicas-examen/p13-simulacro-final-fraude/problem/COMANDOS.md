# Comandos (bloque E)

Completa los huecos `____` (cada hueco puede ser una palabra o varias).

E2. Arrancar la API en local con recarga automatica (solo desarrollo):

```bash
uv run uvicorn ____ ____
```

E3. Comprobar que esta viva y pedir una prediccion:

```bash
curl http://localhost:8000/____
curl -X ____ http://localhost:8000/predict -H "Content-Type: ____" -H "____: cambia-esta-clave" -d '____'
```

E4. Construir la imagen `fraude-api:2.1` y arrancar el contenedor `fraude`:

```bash
docker build -t ____ ____
docker run -d --name fraude -p ____:____ --env-file ____ ____
```

E5. URL donde queda desplegada la API (health) y su documentacion:

- Health: ____
- Documentacion: ____
