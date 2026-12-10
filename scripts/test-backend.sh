#!/usr/bin/env sh
# Ejecuta la suite de tests del backend.
set -e
cd "$(dirname "$0")/../backend"
python -m pytest "$@"
