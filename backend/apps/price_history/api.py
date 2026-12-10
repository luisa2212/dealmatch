"""API pública del historial de precios (RF-11)."""
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.catalog.api import get_product_or_error

from .services import product_history


class ProductHistoryView(APIView):
    def get(self, request, product_id):
        p, err = get_product_or_error(product_id)
        if err:
            return err
        filas = [{**r, "price": f"{r['price']:.2f}", "checked_at": r["checked_at"].isoformat()}
                 for r in product_history(p)]
        return Response({"product_id": p.pk, "results": filas})
