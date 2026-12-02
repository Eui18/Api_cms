import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent

load_dotenv(RAIZ / ".env", encoding="utf-8-sig")


def _leer_obligatoria(nombre):

    valor = os.getenv(nombre, "").strip()
    if valor == "":
        raise RuntimeError(
            f"Falta la variable de entorno {nombre}. "
            "Copia .env.example como .env y completa tus datos de PostgreSQL."
        )
    return valor


DATABASE_URL = _leer_obligatoria("DATABASE_URL")