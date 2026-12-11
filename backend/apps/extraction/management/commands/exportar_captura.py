"""Exporta la captura revisada a un archivo versionable (capture/snapshot.json).
Solo datos del catálogo y precios: nunca usuarios, sesiones ni administración."""
from pathlib import Path

from django.conf import settings
from django.core.management import call_command
from django.core.management.base import BaseCommand

MODELOS = ["catalog.category", "catalog.brand", "catalog.product", "catalog.productimage",
           "catalog.productspecification", "stores.store", "offers.offer", "comparison.productmatch",
           "price_history.pricerecord"]


class Command(BaseCommand):
    help = "Exporta catálogo, tiendas, ofertas, coincidencias e historial a JSON."

    def add_arguments(self, parser):
        parser.add_argument("--output", default=str(settings.CAPTURE_SNAPSHOT_PATH))

    def handle(self, *args, output, **opts):
        destino = Path(output)
        destino.parent.mkdir(parents=True, exist_ok=True)
        call_command("dumpdata", *MODELOS, indent=1, output=str(destino))
        self.stdout.write(f"Captura exportada en {destino}")
