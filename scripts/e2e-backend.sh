#!/usr/bin/env sh
# Backend para E2E: base propia (backend/e2e.sqlite3) con datos canónicos ficticios. No toca la demo.
set -e
cd "$(dirname "$0")/../backend"
export DJANGO_SETTINGS_MODULE=config.settings.e2e
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
"$PY" manage.py migrate --noinput -v0
"$PY" manage.py sembrar_e2e
exec "$PY" manage.py runserver "127.0.0.1:${1:-8010}" --noreload
