import os
from pathlib import Path

from dotenv import load_dotenv

RAIZ = Path(__file__).resolve().parent

load_dotenv(RAIZ / ".env", encoding="utf-8-sig")


def _leer_obligatoria(nombre: str) -> str:
    valor = os.getenv(nombre, "").strip()
    if valor == "":
        raise RuntimeError(
            f"Falta la variable de entorno {nombre}. "
            "Copia .env.example como .env y completa la configuración."
        )
    return valor


DATABASE_URL = _leer_obligatoria("DATABASE_URL")
AUTH_SECRET_KEY = _leer_obligatoria("AUTH_SECRET_KEY")
AUTH_TOKEN_EXPIRE_MINUTES = int(os.getenv("AUTH_TOKEN_EXPIRE_MINUTES", "480"))

ADMIN_BOOTSTRAP_USERNAME = os.getenv("ADMIN_BOOTSTRAP_USERNAME", "").strip()
ADMIN_BOOTSTRAP_PASSWORD = os.getenv("ADMIN_BOOTSTRAP_PASSWORD", "").strip()

BUILDER_API_URL = os.getenv("BUILDER_API_URL", "http://localhost:8001").strip().rstrip("/")
BUILDER_API_KEY = os.getenv("BUILDER_API_KEY", "").strip()
BUILDER_TIMEOUT_SECONDS = float(os.getenv("BUILDER_TIMEOUT_SECONDS", "15"))

METRICS_API_URL = os.getenv("METRICS_API_URL", "http://localhost:8002").strip().rstrip("/")
METRICS_ADMIN_API_KEY = os.getenv("METRICS_ADMIN_API_KEY", "").strip()
METRICS_TIMEOUT_SECONDS = float(os.getenv("METRICS_TIMEOUT_SECONDS", "5"))
