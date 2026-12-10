"""API pública de catálogo: categorías, búsqueda, exploración y detalle (RF-01…RF-08, RF-18).
Solo lectura; solo consulta la base de datos (RNF-05)."""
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


class CategoryListView(APIView):
    def get(self, request):
        filas = [{"id": c.pk, "name": c.name, "slug": slugify(c.name)} for c in Category.objects.active()]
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
