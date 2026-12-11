"""Configuración común a todos los entornos (SYSTEM_ARCHITECTURE §2)."""
from pathlib import Path

from config.env import env, env_bool, env_list

BASE_DIR = Path(__file__).resolve().parents[2]

DJANGO_APPS = [
    "common.apps.DealMatchAdminConfig",  # admin con acceso Google + lista de correos
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
]
THIRD_PARTY_APPS = ["rest_framework"]
LOCAL_APPS = [
    "apps.catalog",
    "apps.stores",
    "apps.offers",
    "apps.comparison",
    "apps.price_history",
    "apps.extraction",
]
INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"
WSGI_APPLICATION = "config.wsgi.application"

TEMPLATES = [{
    "BACKEND": "django.template.backends.django.DjangoTemplates",
    "DIRS": [BASE_DIR / "templates"],
    "APP_DIRS": True,
    "OPTIONS": {"context_processors": [
        "django.template.context_processors.request",
        "django.contrib.auth.context_processors.auth",
        "django.contrib.messages.context_processors.messages",
    ]},
}]

ALLOWED_HOSTS = env_list("DJANGO_ALLOWED_HOSTS", "localhost,127.0.0.1")

# Idioma español (RNF-02). Zona horaria: PROPUESTA, confirmar.
LANGUAGE_CODE = "es"
TIME_ZONE = "UTC"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATIC_ROOT = BASE_DIR / "staticfiles"
DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"

REST_FRAMEWORK = {
    "DEFAULT_RENDERER_CLASSES": ["rest_framework.renderers.JSONRenderer"],
    "DEFAULT_PARSER_CLASSES": ["rest_framework.parsers.JSONParser"],
    # API pública de solo lectura (T-API-015): las vistas solo definen GET.
    "DEFAULT_PERMISSION_CLASSES": ["rest_framework.permissions.AllowAny"],
    "EXCEPTION_HANDLER": "common.api.exception_handler",
    "UNAUTHENTICATED_USER": None,
}

REDIS_URL = env("REDIS_URL", "redis://localhost:6379/0")
CELERY_BROKER_URL = REDIS_URL
CELERY_RESULT_BACKEND = REDIS_URL
CELERY_TIMEZONE = TIME_ZONE

# --- Reglas de dominio (Fase 1). PROVISIONALES hasta cerrar docs/tdd/09_DECISIONES_PENDIENTES ---
BASE_CURRENCY = "USD"                    # RN-1. D-05: otras monedas no compiten por Mejor precio.
BEST_PRICE_SINGLE_OFFER = True           # D-10 pendiente.
PRICE_HISTORY_RECORD_UNCHANGED = False   # D-09 pendiente: solo se guarda histórico si cambia el precio.
MATCH_AUTO_APPROVE = True                # Propuesta: equivalentes exactos se aprueban solos (RN-4 lo permite).
SEARCH_PAGE_SIZE = 20                    # Propuesta (T-SRC-010).
SEARCH_MAX_PAGE_SIZE = 50
RECENT_OFFERS_LIMIT = 12                 # Propuesta (UI §2, T-API-012).

# --- Extracción (Fase 3). D-01 = CAPTURA ÚNICA para la demo: nada se programa por defecto. ---
# El código de tareas programadas existe (apps/extraction/tasks.py) pero solo se registra en
# Celery beat si se activa explícitamente. worker/beat van en el perfil opcional "programado".
EXTRACTION_SCHEDULE_ENABLED = env_bool("EXTRACTION_SCHEDULE_ENABLED", False)
EXTRACTION_SCHEDULE_HOURS = int(env("EXTRACTION_SCHEDULE_HOURS", "24") or 24)  # D-01: solo si se activa
EXTRACTION_USER_AGENT = env("EXTRACTION_USER_AGENT", "DealMatchBot/0.1 (+demo academica)")
CAPTURE_SNAPSHOT_PATH = BASE_DIR / "capture" / "snapshot.json"

# --- Acceso administrativo (USER_FLOWS §7, RNF-08). D-06: mecanismo PROPUESTO, lista exacta de correos. ---
GOOGLE_OAUTH_CLIENT_ID = env("GOOGLE_OAUTH_CLIENT_ID")
ADMIN_ALLOWED_EMAILS = [e.lower() for e in env_list("ADMIN_ALLOWED_EMAILS")]  # vacía = nadie entra
ADMIN_IDENTITY_VERIFIER = env("ADMIN_IDENTITY_VERIFIER", "common.auth.identidad.VerificadorGoogle")
LOGIN_URL = "/admin/login/"
