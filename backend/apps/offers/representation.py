"""Representación honesta de una oferta (RN-5, RN-7, RN-8, RF-18)."""
from apps.stores.representation import store_summary

DISPONIBILIDAD = {"unknown": "no_confirmado", "in_stock": "disponible", "out_of_stock": "agotado"}


def offer_summary(offer) -> dict:
    tiene_fecha = offer.last_checked_at is not None
    return {
        "id": offer.pk,
        "store": store_summary(offer.store),
        "title": offer.title,
        "url": offer.listing_url,
        # Sin fecha de consulta no se presenta precio (T-OFF-013).
        "price": f"{offer.current_price:.2f}" if tiene_fecha else None,
        "currency": offer.currency,
        "price_kind": "precio_publicado",
        "shipping_cost": f"{offer.shipping_cost:.2f}" if offer.shipping_cost is not None else None,
        "charges_may_not_be_included": offer.shipping_cost is None,
        "availability": DISPONIBILIDAD[offer.availability],
        "availability_source": "tienda" if offer.availability != "unknown" else None,
        "checked_at": offer.last_checked_at.isoformat() if tiene_fecha else None,
        "is_current": offer.is_current(),
        "source": offer.source,
    }
