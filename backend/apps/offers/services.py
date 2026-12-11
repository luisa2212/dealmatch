"""Registro de observaciones de precio: única puerta de entrada de precios al sistema."""
from urllib.parse import urlsplit, urlunsplit

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.price_history.models import PriceRecord
from common.text import normalize_attributes

from .models import Offer
from .prices import normalize_price, normalize_shipping

AVAILABILITY_INPUT = {None: "unknown", "": "unknown", "unknown": "unknown",
                      "in_stock": "in_stock", "out_of_stock": "out_of_stock"}


def listing_key(url: str) -> str:
    """Identidad estable del listado; rechaza URLs no absolutas http/https (T-OFF-014)."""
    partes = urlsplit((url or "").strip())
    if partes.scheme.lower() not in ("http", "https") or not partes.netloc or " " in url.strip():
        raise ValidationError(f"URL de listado inválida: {url!r}")
    path = partes.path.rstrip("/") or "/"
    return urlunsplit((partes.scheme.lower(), partes.netloc.lower(), path, partes.query, ""))


@transaction.atomic
def record_observation(*, store, listing_url, title, price, currency, checked_at,
                       availability=None, shipping_cost=None, listing_attributes=None,
                       source=None) -> Offer:
    if store is None:
        raise ValidationError("Un precio sin tienda no se acepta (RN-2).")
    if not listing_url:
        raise ValidationError("Un precio sin listado no se acepta (RN-2).")
    if checked_at is None:
        raise ValidationError("Un precio sin fecha de consulta no se acepta (RNF-09).")
    if not currency or len(currency.strip()) != 3:
        raise ValidationError("Un precio sin moneda ISO no se acepta (RNF-09).")
    if availability not in AVAILABILITY_INPUT:
        raise ValidationError(f"Disponibilidad desconocida: {availability!r}")
    key = listing_key(listing_url)
    valor = normalize_price(price)
    envio = normalize_shipping(shipping_cost)
    moneda = currency.strip().upper()

    offer = Offer.objects.select_for_update().filter(store=store, listing_key=key).first()
    cambio = offer is None or offer.current_price != valor or offer.currency != moneda
    if offer is None:
        offer = Offer(store=store, listing_key=key)
    offer.listing_url = listing_url.strip()
    offer.title = title
    offer.current_price = valor
    offer.currency = moneda
    offer.shipping_cost = envio
    offer.availability = AVAILABILITY_INPUT[availability]
    offer.listing_attributes = normalize_attributes(listing_attributes)
    offer.listing_removed = False
    if source:
        offer.source = source
    if offer.last_checked_at is None or checked_at >= offer.last_checked_at:
        offer.last_checked_at = checked_at
    offer.save()
    # D-09 PENDIENTE: por defecto solo se guarda histórico cuando cambia el precio.
    if cambio or getattr(settings, "PRICE_HISTORY_RECORD_UNCHANGED", False):
        PriceRecord.objects.create(offer=offer, price=valor, currency=moneda, checked_at=checked_at)
    return offer
