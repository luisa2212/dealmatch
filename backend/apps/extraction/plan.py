"""Límites del plan de captura (D-15): N productos por categoría con al menos M tiendas.
Lo que no cumple se desactiva (baja lógica), nunca se borra."""
from django.db.models import Count, Q

from apps.catalog.models import Category, Product


def apply_plan_limits(*, max_per_category, min_stores) -> dict:
    informe = {}
    for cat in Category.objects.filter(is_active=True):
        qs = (Product.objects.filter(category=cat)
              .annotate(tiendas=Count("matches__offer__store", distinct=True,
                                      filter=Q(matches__status="approved", matches__offer__store__is_active=True)))
              .order_by("-tiendas", "id"))
        activos, sin, sobran = [], 0, 0
        for p in qs:
            if p.tiendas < min_stores:
                sin += 1
            elif len(activos) < max_per_category:
                activos.append(p.pk)
            else:
                sobran += 1
        Product.objects.filter(category=cat).exclude(pk__in=activos).update(is_active=False)
        Product.objects.filter(pk__in=activos).update(is_active=True)
        informe[cat.name] = {"activos": len(activos), "sin_tiendas_suficientes": sin, "sobrantes": sobran}
    return informe
