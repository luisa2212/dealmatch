"""Siembra los datos canónicos FICTICIOS de docs/tdd/00 §5 para las pruebas E2E (docs/tdd/06).
Solo funciona con config.settings.e2e: nunca toca la base de la demo."""
import json
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.management import BaseCommand, CommandError, call_command
from django.utils import timezone

from apps.catalog.models import Category, Product, ProductSpecification
from apps.comparison.models import ProductMatch
from apps.extraction.models import ExtractionRun
from apps.offers.services import record_observation
from apps.stores.models import Store


class Command(BaseCommand):
    help = "Datos canónicos ficticios para E2E (solo con config.settings.e2e)."

    def handle(self, *args, **opts):
        if not getattr(settings, "E2E", False):
            raise CommandError("sembrar_e2e solo corre con DJANGO_SETTINGS_MODULE=config.settings.e2e")
        call_command("flush", "--noinput", verbosity=0)
        # Las 5 categorías iniciales salen del archivo de datos, no del código (RF-14, T-CAT-003).
        iniciales = json.loads((Path(__file__).resolve().parents[2] / "data" / "initial_categories.json")
                               .read_text(encoding="utf-8"))
        for nombre in iniciales:
            Category.objects.get_or_create(name=nombre)
        ahora = timezone.now()
        hace = lambda **kw: ahora - timedelta(**kw)  # noqa: E731
        tec = Category.objects.get(name=iniciales[0])   # P1, P2 (00 §5)
        ele = Category.objects.get(name=iniciales[2])   # P3
        Category.objects.create(name="Categoría inactiva", is_active=False)

        t = {x: Store.objects.create(name=f"Tienda {x}", base_url=f"https://tienda{x.lower()}.example")
             for x in "ABCDE"}
        t["B"].requires_javascript = True
        t["B"].save()
        t["E"].extraction_allowed = False
        t["E"].save()

        p1 = Product.objects.create(name="Teléfono X 128 GB Negro", category=tec,
                                    description="Teléfono de prueba para las pruebas E2E.",
                                    variant_attributes={"capacidad": "128 GB", "color": "Negro"})
        ProductSpecification.objects.create(product=p1, key="Capacidad", value="128 GB")
        ProductSpecification.objects.create(product=p1, key="Color", value="Negro")
        Product.objects.create(name="Teléfono X 256 GB Negro", category=tec,
                               variant_attributes={"capacidad": "256 GB", "color": "Negro"})
        p3 = Product.objects.create(name="Licuadora Y 600 W", category=ele)
        Product.objects.create(name="Producto desactivado P4", category=tec, is_active=False)
        Product.objects.create(name="Producto sin imagen P5", category=ele)

        def oferta(tienda, precio, prod, estado="approved", checked=None, **kw):
            o = record_observation(store=tienda, listing_url=f"{tienda.base_url}/p/{prod.pk}",
                                   title=kw.pop("title", prod.name), price=precio, currency="USD",
                                   checked_at=checked or hace(hours=2), **kw)
            ProductMatch.objects.create(offer=o, product=prod, status=estado)
            return o

        # Historial de P1 con un hueco (T-E2E-006): A tiene dos registros separados por 20 días.
        oferta(t["A"], "829.00", p1, checked=hace(days=21), availability="in_stock")
        record_observation(store=t["A"], listing_url=f"{t['A'].base_url}/p/{p1.pk}", title=p1.name,
                           price="799.00", currency="USD", checked_at=hace(hours=2), availability="in_stock")
        oferta(t["B"], "779.00", p1, checked=hace(days=1))
        oferta(t["C"], "749.00", p1, estado="pending")
        oferta(t["D"], "700.00", p1)
        t["D"].deactivate()

        oferta(t["A"], "50.00", p3, shipping_cost="10.00", availability="in_stock")
        oferta(t["B"], "55.00", p3)

        ExtractionRun.objects.create(store=t["A"], source="html", status="ok", processed=2, updated=2,
                                     finished_at=ahora)
        ExtractionRun.objects.create(store=t["C"], source="html", status="failed", errors=1,
                                     error_detail=["TimeoutError: Tienda C no respondió"], finished_at=ahora)
        self.stdout.write("Datos E2E sembrados.")
