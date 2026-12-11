#!/usr/bin/env sh
# Pruebas de punta a punta (docs/tdd/06) en escritorio y móvil: npm run test:e2e
set -e
cd "$(dirname "$0")/../frontend"
[ -d node_modules ] || npm install
exec npx playwright test "$@"
