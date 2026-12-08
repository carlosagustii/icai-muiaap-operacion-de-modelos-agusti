"""Configuracion de la API: la API key sale del entorno o de .env (D1)."""
import os

from dotenv import load_dotenv

# TODO D1a: carga las variables del fichero .env


def obtener_api_key() -> str | None:
    """Clave que deben enviar los clientes, o None si no esta configurada."""
    # TODO D1b: lee API_KEY del entorno AQUI DENTRO (no al importar). Vacia o ausente -> None.
    raise NotImplementedError("TODO D1b: obtener_api_key")
