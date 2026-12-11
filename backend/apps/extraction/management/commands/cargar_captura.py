"""Carga la captura versionada en cualquier entorno (dev sin Docker o Docker Compose).
Idempotente: cargarla dos veces deja los mismos datos. Si no hay archivo, no hace nada."""
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = "Carga capture/snapshot.json (datos de la demo)."

    def add_arguments(self, parser):
        parser.add_argument("--input", default=str(settings.CAPTURE_SNAPSHOT_PATH))

    def handle(self, *args, input, **opts):
        origen = Path(input)
        if not origen.exists():
            self.stdout.write(f"No hay captura que cargar ({origen}); se continúa sin datos de demo.")
            return
        call_command("loaddata", str(origen), verbosity=0)
        self.stdout.write(f"Captura cargada desde {origen}")
