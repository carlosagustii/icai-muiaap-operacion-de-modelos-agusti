"""Configuracion de la API: la API key sale del entorno o de .env (C1)."""
import os

from dotenv import load_dotenv

# TODO C1a: carga las variables del fichero .env


def obtener_api_key() -> str | None:
    """Clave que deben enviar los clientes, o None si no esta configurada."""
    # TODO C1b: lee API_KEY del entorno AQUI DENTRO (no al importar). Vacia o ausente -> None.
    load_dotenv()
    key = os.getenv("API_KEY")
    if key:
        return key
    else:
        return None
