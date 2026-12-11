"""CAPTURA ÚNICA (D-01): lee el plan, captura una sola vez de datasets y páginas públicas,
fija las coincidencias revisadas y aplica los límites D-15. No programa nada.

    python manage.py capturar --config capture/plan_panama.json
Después: python manage.py exportar_captura   (genera capture/snapshot.json para el repo)
"""
import json
from collections import defaultdict
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from apps.catalog.models import Brand, Category, Product
from apps.extraction.base import ExtractionResult
from apps.extraction.collect import dataset_listings, web_collector
from apps.extraction.plan import apply_plan_limits
from apps.extraction.runner import run_stores
from apps.stores.models import Store
from common.text import fold

STORE_FIELDS = {"base_url", "logo_url", "is_active", "extractor_type", "requires_javascript",
                "extraction_allowed", "request_delay_seconds", "max_requests_per_run"}


class Command(BaseCommand):
    help = "Captura única de precios (datasets + páginas públicas) según un plan JSON."

    def add_arguments(self, parser):
        parser.add_argument("--config", required=True)
        parser.add_argument("--solo", nargs="*", default=None,
                            help="Procesar solo las fuentes con estos 'id' (opcional).")

    def handle(self, *args, config, solo=None, **opts):
        ruta = Path(config)
        plan = json.loads(ruta.read_text(encoding="utf-8"))
        base_dir = ruta.parent
        ua = plan.get("user_agent") or settings.EXTRACTION_USER_AGENT
        curated = self._catalogo(plan)

        for source in plan.get("sources", []):
            if solo and source.get("id") not in solo:
                continue
            tipo = source["type"]
            if tipo in ("web", "shopify"):
                datos = {k: v for k, v in source["store"].items() if k in STORE_FIELDS}
                store, _ = Store.objects.update_or_create(name=source["store"]["name"], defaults=datos)
                runs = run_stores([store], web_collector(source, ua), curated=curated, source=tipo)
            else:
                res = dataset_listings(source, base_dir)
                por_tienda = defaultdict(list)
                for l in sorted(res.listings, key=lambda l: l.checked_at):
                    por_tienda[l.store].append(l)
                cfg_tiendas = source.get("stores") if isinstance(source.get("stores"), dict) else {}
                stores = []
                for nombre in por_tienda:
                    datos = {k: v for k, v in (cfg_tiendas.get(nombre) or {}).items() if k in STORE_FIELDS}
                    datos.setdefault("base_url", source.get("dataset_url") or "https://www.datosabiertos.gob.pa")
                    stores.append(Store.objects.update_or_create(name=nombre, defaults=datos)[0])
                primero = [True]

                def collect(store, _p=por_tienda, _w=res.warnings, _f=primero):
                    avisos = _w if _f[0] else []
                    _f[0] = False
                    return ExtractionResult(listings=_p[store.name], warnings=avisos)
                runs = run_stores(stores, collect, curated=curated, source=tipo)
            for r in runs:
                self.stdout.write(f"[{tipo}] {r.store.name}: {r.status} · nuevos {r.created} · "
                                  f"actualizados {r.updated} · inválidos {r.invalid} · errores {r.errors}")

        lim = plan.get("limits")
        if lim:
            informe = apply_plan_limits(max_per_category=lim["max_products_per_category"],
                                        min_stores=lim["min_stores_per_product"])
            for cat, d in informe.items():
                self.stdout.write(f"{cat}: {d['activos']} productos activos · {d['sin_tiendas_suficientes']} sin "
                                  f"tiendas suficientes · {d['sobrantes']} sobrantes")

    @transaction.atomic
    def _catalogo(self, plan):
        nombres = list(plan.get("categories") or [])
        nombres += [p["category"] for p in plan.get("products", []) if p["category"] not in nombres]
        cats = {}
        for n in nombres:
            c = Category.objects.filter(normalized_name=fold(n)).first() or Category(name=n)
            c.name, c.is_active = n, True
            c.save()
            cats[n] = c
        if plan.get("exclusive_categories"):
            Category.objects.exclude(pk__in=[c.pk for c in cats.values()]).update(is_active=False)
        curated = {}
        for p in plan.get("products", []):
            marca = None
            if p.get("brand"):
                marca = (Brand.objects.filter(normalized_name=fold(p["brand"])).first()
                         or Brand.objects.create(name=p["brand"]))
            prod = Product.objects.filter(name=p["name"], category=cats[p["category"]]).first() or Product(
                name=p["name"], category=cats[p["category"]])
            prod.brand, prod.model = marca, p.get("model", "")
            prod.description = p.get("description", "")
            prod.save()
            curated[p["ref"]] = prod
        return curated
