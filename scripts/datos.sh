#!/usr/bin/env sh
# DealMatch — datos de la demo (captura única, D-01).
#   sh scripts/datos.sh cargar     Carga backend/capture/snapshot.json en la BD (idempotente)
#   sh scripts/datos.sh reiniciar  Borra la BD local (SQLite), migra y carga la captura
#   sh scripts/datos.sh capturar   Vuelve a capturar de las fuentes reales (red) y exporta la captura
#   sh scripts/datos.sh exportar   Exporta la BD actual a backend/capture/snapshot.json
# Con Docker Compose:  DOCKER=1 sh scripts/datos.sh cargar   (ejecuta dentro del servicio api)
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
ACCION="${1:-cargar}"

manage() {
  if [ "${DOCKER:-0}" = "1" ]; then
    (cd "$ROOT" && docker compose exec api python manage.py "$@")
  else
    cd "$ROOT/backend"
    [ -x .venv/bin/python ] || "$ROOT/scripts/dev-setup.sh"
    DJANGO_SETTINGS_MODULE="${DJANGO_SETTINGS_MODULE:-config.settings.local}" .venv/bin/python manage.py "$@"
  fi
}

case "$ACCION" in
  cargar)    manage migrate --noinput && manage cargar_captura ;;
  reiniciar)
    [ "${DOCKER:-0}" = "1" ] && { echo "En Docker: docker compose down -v && docker compose up --build"; exit 1; }
    rm -f "$ROOT/backend/db.sqlite3"; manage migrate --noinput && manage cargar_captura ;;
  capturar)  manage migrate --noinput && manage capturar --config capture/plan_panama.json && manage exportar_captura ;;
  exportar)  manage exportar_captura ;;
  *) echo "Uso: sh scripts/datos.sh [cargar|reiniciar|capturar|exportar]"; exit 1 ;;
esac
