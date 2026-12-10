#!/usr/bin/env sh
# DealMatch — UN comando para desarrollo sin Docker:  npm run dev  (o ./scripts/dev.sh)
# Levanta backend (Django + SQLite, :8000) y frontend (Vite, :5173) a la vez.
# Si falta el entorno (venv o node_modules), lo prepara primero con dev-setup.sh.
# Ctrl+C apaga ambos procesos.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"

if [ ! -x "$ROOT/backend/.venv/bin/python" ] || [ ! -d "$ROOT/frontend/node_modules" ]; then
  echo "Preparando el entorno por primera vez..."
  "$ROOT/scripts/dev-setup.sh"
fi

"$ROOT/scripts/dev-backend.sh" &
BACK=$!
"$ROOT/scripts/dev-frontend.sh" &
FRONT=$!

parar() { kill "$BACK" "$FRONT" 2>/dev/null || true; }
trap 'parar; exit 0' INT TERM
trap parar EXIT

echo "DealMatch dev → Frontend: http://localhost:${FRONTEND_PORT:-5173}   API: http://localhost:${BACKEND_PORT:-8000}/api/health/"
# Si uno de los dos se cae, se apaga el otro.
while kill -0 "$BACK" 2>/dev/null && kill -0 "$FRONT" 2>/dev/null; do sleep 1; done
echo "Un proceso terminó; apagando el resto."
exit 1
