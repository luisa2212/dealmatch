"""Consulta del historial de un producto canónico (RF-11)."""
from apps.stores.representation import store_summary

from .models import PriceRecord


def product_history(product) -> list[dict]:
    """Solo ofertas con coincidencia APROBADA (RN-3, T-HIS-008), orden ascendente (T-HIS-005)."""
    registros = (PriceRecord.objects
                 .filter(offer__match__product=product, offer__match__status="approved")
                 .select_related("offer__store").order_by("checked_at", "id"))
    return [{"offer_id": r.offer_id, "store": store_summary(r.offer.store), "price": r.price,
             "currency": r.currency, "checked_at": r.checked_at} for r in registros]


def build_series(records) -> list[dict]:
    """Puntos reales ordenados; los huecos quedan como huecos (T-HIS-006)."""
    return sorted(({"checked_at": r["checked_at"], "price": r["price"]} for r in records),
                  key=lambda p: p["checked_at"])
