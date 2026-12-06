# Comandos Docker (bloque D3)

Construir la imagen, con el nombre y la etiqueta `devoluciones-api:1.0`:

```bash
docker ____ -t ____ .
```

Arrancar un contenedor en segundo plano, llamado `devoluciones`, publicando el
puerto 8000 y pasando los secretos desde `.env` (no estan dentro de la imagen):

```bash
docker run ____ --name devoluciones ____ ____ devoluciones-api:1.0
```

Preguntas:

1. ¿Por qué la API debe escuchar en `0.0.0.0` y no en `127.0.0.1` dentro del contenedor?
   Respuesta: ____

2. ¿Por qué se copian `pyproject.toml` y `uv.lock` antes que el resto del código?
   Respuesta: ____

3. ¿Por qué `.env` está en `.dockerignore`?
   Respuesta: ____
