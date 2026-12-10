"""Producción. DEBUG forzado a False (T-NFR-005); secretos obligatorios (T-NFR-004)."""
from config.env import env_list, require_env
from config.settings._postgres import postgres_from_env

from .base import *  # noqa: F401,F403

DEBUG = False
SECRET_KEY = require_env("DJANGO_SECRET_KEY")
require_env("DJANGO_ALLOWED_HOSTS")
ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS")
DATABASES = {"default": postgres_from_env()}
require_env("REDIS_URL")

SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
