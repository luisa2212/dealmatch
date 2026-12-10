#!/usr/bin/env sh
# Frontend Vite en modo desarrollo. /api se redirige al backend local.
# Puertos configurables: FRONTEND_PORT (5173) y BACKEND_PORT (8000).
set -e
cd "$(dirname "$0")/../frontend"
export VITE_API_PROXY="${VITE_API_PROXY:-http://localhost:${BACKEND_PORT:-8000}}"
exec npm run dev -- --port "${FRONTEND_PORT:-5173}" --strictPort
