"""Lectura de variables de entorno. RNF-08: secretos solo por entorno, nunca en el repo."""
import os

from django.core.exceptions import ImproperlyConfigured

# Variables que el sistema necesita en un despliegue real (deben figurar en .env.example).
REQUIRED_ENV_VARS = [
    "DJANGO_SECRET_KEY", "DJANGO_DEBUG", "DJANGO_ALLOWED_HOSTS",
    "POSTGRES_DB", "POSTGRES_USER", "POSTGRES_PASSWORD", "POSTGRES_HOST", "POSTGRES_PORT",
    "REDIS_URL",
    "GOOGLE_OAUTH_CLIENT_ID", "GOOGLE_OAUTH_CLIENT_SECRET", "ADMIN_ALLOWED_EMAILS",
]


def require_env(name: str) -> str:
    """Devuelve la variable o falla temprano. El mensaje nunca incluye valores."""
    value = os.environ.get(name, "").strip()
    if not value:
        raise ImproperlyConfigured(
            f"Falta la variable de entorno obligatoria {name}. Defínela en .env (ver .env.example)."
        )
    return value


def env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def env_bool(name: str, default: bool = False) -> bool:
    raw = os.environ.get(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "si", "sí", "on"}


def env_list(name: str, default: str = "") -> list[str]:
    return [p.strip() for p in env(name, default).split(",") if p.strip()]
