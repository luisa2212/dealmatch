#!/usr/bin/env sh
# API Django en modo desarrollo, sin contenedores (SQLite + Celery eager).
# Puerto configurable: BACKEND_PORT (por defecto 8000).
set -e
cd "$(dirname "$0")/../backend"
export DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings.local}"
[ -x .venv/bin/python ] || { echo "Falta el entorno: ejecuta scripts/dev-setup.sh"; exit 1; }
.venv/bin/python manage.py migrate --noinput
exec .venv/bin/python manage.py runserver "0.0.0.0:${BACKEND_PORT:-8000}"
