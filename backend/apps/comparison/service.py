"""Comparación de ofertas y "Mejor precio" (RF-08, RN-3, RN-7, RNF-09).
El backend decide el Mejor precio; la interfaz nunca lo calcula."""
from django.conf import settings

from apps.offers.models import Offer
from apps.offers.representation import offer_summary


def comparable_offers(product):
    """Solo coincidencias APROBADAS de ofertas VIGENTES (RN-3, RF-08)."""
    return (Offer.objects.current()
            .filter(match__product=product, match__status="approved")
            .select_related("store"))


def compare(product) -> dict:
    ofertas = list(comparable_offers(product))
    en_moneda = [o for o in ofertas if o.currency == settings.BASE_CURRENCY]
    # RN-7: solo se suma el envío si TODAS las comparables lo informan de forma clara.
    con_envio = bool(en_moneda) and all(o.shipping_cost is not None for o in en_moneda)
    base = "precio_mas_envio" if con_envio else "precio_publicado"

    def total(o):
        return o.current_price + (o.shipping_cost if con_envio else 0)

    mejor = None
    if en_moneda and (len(en_moneda) > 1 or settings.BEST_PRICE_SINGLE_OFFER):
        minimo = min(total(o) for o in en_moneda)
        empatadas = [o for o in en_moneda if total(o) == minimo]
        # D-03 PENDIENTE: con empate no se destaca ninguna (no se inventa un desempate).
        mejor = empatadas[0] if len(empatadas) == 1 else None
    filas = []
    for o in sorted(ofertas, key=lambda o: (o.currency != settings.BASE_CURRENCY, total(o), o.pk)):
        fila = offer_summary(o)
        fila["comparable"] = o.currency == settings.BASE_CURRENCY
        fila["comparable_total"] = f"{total(o):.2f}" if fila["comparable"] else None
        fila["is_best_price"] = mejor is not None and o.pk == mejor.pk
        filas.append(fila)
    return {
        "product_id": product.pk,
        "currency": settings.BASE_CURRENCY,
        "basis": base,
        "charges_may_not_be_included": base == "precio_publicado",
        "single_offer": len(en_moneda) == 1,
        "best_offer_id": mejor.pk if mejor else None,
        "offers": filas,
    }


def card_summary(product) -> dict:
    """Resumen para la tarjeta, derivado de compare() para que tarjeta y detalle
    nunca discrepen (T-CMP-014, T-API-017). Sin Mejor precio (p. ej. empate, D-03)
    se muestra la oferta comparable más baja, sin la marca."""
    res = compare(product)
    comparables = [o for o in res["offers"] if o["comparable"]]
    elegida = next((o for o in comparables if o["is_best_price"]), comparables[0] if comparables else None)
    return {
        "min_price": elegida["price"] if elegida else None,
        "currency": settings.BASE_CURRENCY,
        "price_checked_at": elegida["checked_at"] if elegida else None,
        "has_best_price": res["best_offer_id"] is not None,
        "store_count": len({o["store"]["id"] for o in res["offers"]}),
    }
