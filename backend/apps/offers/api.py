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
        # Fase 7 (T-EB-103): miniatura y Mejor precio decidido por el backend (mismo servicio que el detalle).
        from apps.comparison.service import compare
        mejores = {}
        filas = []
        for o in qs:
            p = o.match.product
            if p.pk not in mejores:
                mejores[p.pk] = compare(p)["best_offer_id"]
            img = p.images.first()
            filas.append({**offer_summary(o), "is_best_price": mejores[p.pk] == o.pk,
                          "product": {"id": p.pk, "name": p.name, "image": img.url if img else None}})
        return Response({"results": filas})
