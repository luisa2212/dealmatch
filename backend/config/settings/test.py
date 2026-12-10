"""Ejecución de tests. SQLite en memoria para tests unitarios rápidos.
Los tests de integración contra PostgreSQL (p. ej. T-NFR-020) se ejecutarán en CI con el servicio db."""
from config.env import env

from .base import *  # noqa: F401,F403

DEBUG = False
SECRET_KEY = "test-only-key"
ALLOWED_HOSTS = ["testserver", "localhost"]
if env("POSTGRES_HOST"):
    from config.settings._postgres import postgres_from_env
    DATABASES = {"default": postgres_from_env()}
else:
    DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": ":memory:"}}
PASSWORD_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
CELERY_TASK_ALWAYS_EAGER = True
