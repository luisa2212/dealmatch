"""Tiendas Shopify: la ficha pública /products/<handle>.js trae precio (en centavos),
disponibilidad informada por la tienda, imagen y variantes. Sin ORM (T-EXT-002)."""
import json
from decimal import Decimal

from .base import ExtractionResult, Extractor, UnrecognizedStructure
from .listing import NormalizedListing


def product_json_url(base_url, handle) -> str:
    return f"{base_url.rstrip('/')}/products/{handle}.js"


class ShopifyProductExtractor(Extractor):
    def __init__(self, store_name, base_url, fetch=None, currency="USD"):
        self.store_name, self.base_url, self.fetch, self.currency = store_name, base_url.rstrip("/"), fetch, currency

    def extract(self, handle, checked_at, variant=None) -> ExtractionResult:
        return self.parse(self.fetch(product_json_url(self.base_url, handle)), handle=handle,
                          variant=variant, checked_at=checked_at)

    def parse(self, text, *, handle, checked_at, variant=None) -> ExtractionResult:
        try:
            d = json.loads(text)
        except (TypeError, json.JSONDecodeError) as exc:
            raise UnrecognizedStructure(f"{self.store_name}: la ficha {handle} no es JSON") from exc
        variantes = d.get("variants") or []
        if variant is None:
            if not variantes:
                raise UnrecognizedStructure(f"{self.store_name}: {handle} sin variantes")
            v, url = variantes[0], f"{self.base_url}/products/{handle}"
        else:
            v = next((x for x in variantes if str(x.get("id")) == str(variant)), None)
            if v is None:
                raise UnrecognizedStructure(f"{self.store_name}: {handle} no tiene la variante {variant}")
            url = f"{self.base_url}/products/{handle}?variant={variant}"
        centavos = v.get("price")
        if not isinstance(centavos, int) or centavos <= 0:
            raise UnrecognizedStructure(f"{self.store_name}: {handle} sin precio válido")
        titulo = (d.get("title") or "").strip()
        if (v.get("title") or "Default Title") != "Default Title":
            titulo = f"{titulo} {v['title'].strip()}"
        imagen = d.get("featured_image") or ""
        if imagen.startswith("//"):
            imagen = "https:" + imagen
        disponible = v.get("available")
        return ExtractionResult(listings=[NormalizedListing(
            store=self.store_name, url=url, title=titulo, price=Decimal(centavos) / 100,
            currency=self.currency, checked_at=checked_at,
            availability="in_stock" if disponible is True else "out_of_stock" if disponible is False else "unknown",
            image=imagen)])
