#!/usr/bin/env sh
# Prepara el entorno de desarrollo SIN contenedores (Python 3.12 + Node 20).
# Backend: venv + dependencias + migraciones sobre SQLite (config.settings.local).
# Frontend: npm install.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

cd "$ROOT/backend"
[ -d .venv ] || python3 -m venv .venv
# PIP_USER=0: algunas máquinas fuerzan instalaciones --user, que no aplican dentro de un venv.
PIP_USER=0 .venv/bin/pip install -q -r requirements/dev.txt
DJANGO_SETTINGS_MODULE=config.settings.local .venv/bin/python manage.py migrate --noinput
# Datos de la demo (captura única versionada en backend/capture/snapshot.json).
DJANGO_SETTINGS_MODULE=config.settings.local .venv/bin/python manage.py cargar_captura

cd "$ROOT/frontend"
npm install --no-audit --no-fund

echo "Listo. Backend: scripts/dev-backend.sh   Frontend: scripts/dev-frontend.sh"
