"""Desarrollo SIN Docker (Oria Machine / máquina del desarrollador).

PROPUESTA (no está en docs/requirements): aquí se desarrolla todo en dev sin contenedores.
- BD: SQLite en archivo (backend/db.sqlite3, ignorado por git).
- Celery: modo eager (las tareas corren en el mismo proceso), sin Redis.
Para PostgreSQL + Redis reales usar Docker Compose (config.settings.dev).
"""
from config.env import env, env_bool

from .base import *  # noqa: F401,F403
from .base import BASE_DIR

DEBUG = env_bool("DJANGO_DEBUG", True)
SECRET_KEY = env("DJANGO_SECRET_KEY") or "local-only-insecure-key-no-usar-en-produccion"
ALLOWED_HOSTS = ["*"]  # solo desarrollo local

DATABASES = {"default": {
    "ENGINE": "django.db.backends.sqlite3",
    "NAME": BASE_DIR / "db.sqlite3",
}}

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True
CELERY_BROKER_URL = "memory://"
CELERY_RESULT_BACKEND = "cache+memory://"
