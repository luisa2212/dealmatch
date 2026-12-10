"""Ofertas recientes para inicio (UI §2, T-API-012): solo con fecha de consulta confiable,
coincidencia aprobada, tienda activa y producto/categoría activos; la más reciente primero."""
from django.conf import settings
from rest_framework.response import Response
from rest_framework.views import APIView

from common.api import int_param

from .models import Offer
from .representation import offer_summary


class RecentOffersView(APIView):
    def get(self, request):
        limite = min(int_param(request, "limit", settings.RECENT_OFFERS_LIMIT), settings.RECENT_OFFERS_LIMIT)
        qs = (Offer.objects.current()
              .filter(match__status="approved", match__product__is_active=True,
                      match__product__category__is_active=True)
              .select_related("store", "match__product")
              .order_by("-last_checked_at", "-id")[:limite])
        filas = [{**offer_summary(o), "product": {"id": o.match.product_id, "name": o.match.product.name}}
                 for o in qs]
        return Response({"results": filas})
