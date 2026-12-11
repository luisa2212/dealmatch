"""API pública de catálogo: categorías, búsqueda, exploración y detalle (RF-01…RF-08, RF-18).
Solo lectura; solo consulta la base de datos (RNF-05)."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils.text import slugify
from rest_framework.views import APIView

from apps.comparison.service import compare
from common.api import error, int_param
from rest_framework.response import Response

from .models import Category, Product
from .representation import product_detail
from .search import CategoryUnavailable, explore_category, search_products


def _listado(request):
    return {"page": int_param(request, "page", 1), "page_size": int_param(request, "page_size"),
            "ordering": request.query_params.get("ordering") or "name"}


def get_product_or_error(product_id):
    """(producto, None) o (None, respuesta 404/410). Inactivo => 410 identificable (T-API-010)."""
    p = Product.objects.select_related("brand", "category").filter(pk=product_id).first()
    if p is None:
        return None, error(404, "No encontramos ese producto.")
    if not p.is_active:
        return None, error(410, "Este producto ya no está disponible.", status="inactivo")
    return p, None


def _conteos():
    """Productos activos y precios comparables (coincidencia aprobada, oferta vigente) por categoría.
    Alimenta el dato útil de cada bloque bento (fase 7, T-EB-101/102)."""
    from apps.offers.models import Offer
    prods, ofs = {}, {}
    for cat_id in Product.objects.filter(is_active=True).values_list("category_id", flat=True):
        prods[cat_id] = prods.get(cat_id, 0) + 1
    vigentes = (Offer.objects.current()
                .filter(match__status="approved", match__product__is_active=True)
                .values_list("match__product__category_id", flat=True))
    for cat_id in vigentes:
        ofs[cat_id] = ofs.get(cat_id, 0) + 1
    return prods, ofs


def _resumen_bento(cat) -> dict:
    """Fase 8 (T-EB-110..113): miniaturas, precio de entrada y ahorro máximo reales.
    Todo sale de compare()/card_summary(), igual que la tarjeta y el detalle."""
    from decimal import Decimal
    from apps.comparison.service import card_summary, compare
    productos = (Product.objects.filter(category=cat, is_active=True,
                                        matches__status="approved").distinct()
                 .prefetch_related("images").order_by("id"))
    preview, minimo, ahorro = [], None, None
    for p in productos:
        tarjeta = card_summary(p)
        if tarjeta["min_price"] is None:
            continue
        precio = Decimal(tarjeta["min_price"])
        minimo = precio if minimo is None or precio < minimo else minimo
        totales = [Decimal(o["comparable_total"]) for o in compare(p)["offers"] if o["comparable"]]
        if len(totales) > 1 and min(totales) > 0:
            pct = (max(totales) - min(totales)) / max(totales) * 100
            ahorro = pct if ahorro is None or pct > ahorro else ahorro
        img = next(iter(p.images.all()), None)
        if img and len(preview) < 3:
            preview.append({"id": p.pk, "name": p.name, "image": img.url})
    from decimal import ROUND_HALF_UP
    return {"preview": preview, "min_price": f"{minimo:.2f}" if minimo is not None else None,
            "currency": settings.BASE_CURRENCY,
            "max_savings_pct": int(ahorro.quantize(Decimal("1"), ROUND_HALF_UP)) if ahorro is not None else None}


class CategoryListView(APIView):
    def get(self, request):
        prods, ofs = _conteos()
        filas = [{"id": c.pk, "name": c.name, "slug": slugify(c.name),
                  "product_count": prods.get(c.pk, 0), "offer_count": ofs.get(c.pk, 0),
                  **_resumen_bento(c)}
                 for c in Category.objects.active()]
        return Response({"results": filas})


class CategoryProductsView(APIView):
    def get(self, request, category_id):
        try:
            return Response(explore_category(category_id, **_listado(request)))
        except CategoryUnavailable:
            return error(404, "No encontramos esa categoría.")


class ProductSearchView(APIView):
    def get(self, request):
        q = request.query_params.get("q", "")
        if not q.strip():
            raise ValidationError("Escribe qué producto buscas.")
        categoria = int_param(request, "category")
        return Response(search_products(q, category=categoria, **_listado(request)))


class ProductDetailView(APIView):
    def get(self, request, product_id):
        p, err = get_product_or_error(product_id)
        if err:
            return err
        return Response({**product_detail(p), "comparison": compare(p)})
