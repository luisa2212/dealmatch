"""Pruebas E2E (docs/tdd/06): SQLite propio, datos canónicos ficticios (00 §5), sin red externa.
El panel usa el verificador de desarrollo (identidad simulada, T-AUT-007)."""
from .local import *  # noqa: F401,F403
from .local import BASE_DIR

DEBUG = True
DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": BASE_DIR / "e2e.sqlite3"}}
ADMIN_IDENTITY_VERIFIER = "common.auth.identidad.VerificadorDesarrollo"
ADMIN_ALLOWED_EMAILS = ["admin@dealmatch.test"]
GOOGLE_OAUTH_CLIENT_ID = ""
E2E = True
