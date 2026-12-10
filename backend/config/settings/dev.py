"""Desarrollo local con Docker Compose."""
from config.env import env, env_bool
from config.settings._postgres import postgres_from_env

from .base import *  # noqa: F401,F403

DEBUG = env_bool("DJANGO_DEBUG", True)
SECRET_KEY = env("DJANGO_SECRET_KEY") or "dev-only-insecure-key-no-usar-en-produccion"
DATABASES = {"default": postgres_from_env()}
