#!/usr/bin/env sh
# Ejecuta la suite de tests del backend.
set -e
cd "$(dirname "$0")/../backend"
PY=.venv/bin/python; [ -x "$PY" ] || PY=python3
"$PY" -m pytest "$@"
