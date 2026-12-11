"""Ingesta: listados normalizados → ofertas, historial y coincidencias (T-EXT-030…033).
Cada listado va en su propia transacción: un error no deja ofertas a medias ni detiene el resto."""
from django.core.exceptions import ValidationError
from django.db import transaction

from apps.catalog.models import Product, ProductImage
from apps.comparison.matching import link_offer
from apps.comparison.models import ProductMatch
from apps.offers.models import Offer
from apps.offers.services import listing_key, record_observation

from .observability import redact


def _candidatos(offer):
    return Product.objects.active().select_related("category")


def ingest_listings(store, listings, curated=None, errors_out=None) -> dict:
    """curated: {product_ref: Product} del plan de captura revisado. Si el listado trae
    product_ref, la coincidencia la fija el plan (aprobación manual registrada), no la heurística."""
    stats = {"procesados": 0, "nuevos": 0, "actualizados": 0, "invalidos": 0, "errores": 0}
    for l in listings:
        stats["procesados"] += 1
        try:
            if l.store != store.name:
                raise ValidationError(f"el listado es de {l.store!r}, no de {store.name!r}")
            producto = None
            if l.product_ref:
                producto = (curated or {}).get(l.product_ref)
                if producto is None:
                    raise ValidationError(f"referencia de producto desconocida: {l.product_ref!r}")
            with transaction.atomic():
                existia = Offer.objects.filter(store=store, listing_key=listing_key(l.url)).exists()
                offer = record_observation(
                    store=store, listing_url=l.url, title=l.title, price=l.price, currency=l.currency,
                    checked_at=l.checked_at, availability=l.availability, shipping_cost=l.shipping,
                    listing_attributes=l.attributes, source=l.origin)
                if producto is not None:
                    ProductMatch.objects.update_or_create(offer=offer, defaults={
                        "product": producto, "status": ProductMatch.Status.APPROVED, "decided_manually": True,
                        "reason": "aprobada en la revisión del plan de captura (D-01)"})
                    if l.image and not producto.images.exists():
                        ProductImage.objects.create(product=producto, url=l.image)
                else:
                    link_offer(offer, _candidatos(offer))
            stats["actualizados" if existia else "nuevos"] += 1
        except (ValidationError, ValueError) as exc:
            stats["errores"] += 1
            if errors_out is not None:
                errors_out.append(redact(f"{l.url}: {exc}"))
    return stats
