"""Extractores HTML: datos estructurados schema.org (JSON-LD) que las tiendas publican.
Estático (HTTP) o con navegador solo si la tienda requiere JavaScript (ARQ §2, T-EXT-005/006)."""
import json
from html.parser import HTMLParser

from .base import ExtractionResult, Extractor, UnrecognizedStructure
from .listing import InvalidValue, NormalizedListing, parse_availability, parse_price


class _JsonLdScripts(HTMLParser):
    def __init__(self):
        super().__init__()
        self.blocks, self._dentro, self._buf = [], False, []

    def handle_starttag(self, tag, attrs):
        if tag == "script" and (dict(attrs).get("type") or "").lower() == "application/ld+json":
            self._dentro, self._buf = True, []

    def handle_endtag(self, tag):
        if tag == "script" and self._dentro:
            self.blocks.append("".join(self._buf))
            self._dentro = False

    def handle_data(self, data):
        if self._dentro:
            self._buf.append(data)


def _es_producto(nodo):
    t = nodo.get("@type")
    return t == "Product" or (isinstance(t, list) and "Product" in t)


def _productos(nodo):
    if isinstance(nodo, list):
        for n in nodo:
            yield from _productos(n)
    elif isinstance(nodo, dict):
        if _es_producto(nodo):
            yield nodo
            return
        for clave in ("@graph", "itemListElement", "item", "mainEntity"):
            if clave in nodo:
                yield from _productos(nodo[clave])


def _primero(valor):
    return valor[0] if isinstance(valor, list) and valor else valor


class JsonLdHtmlExtractor(Extractor):
    def __init__(self, store_name, fetch=None):
        self.store_name, self.fetch = store_name, fetch

    def extract(self, url, checked_at) -> ExtractionResult:
        return self.parse(self.fetch(url), checked_at=checked_at)

    def parse(self, html, checked_at) -> ExtractionResult:
        lector = _JsonLdScripts()
        lector.feed(html or "")
        productos = []
        for bloque in lector.blocks:
            try:
                productos.extend(_productos(json.loads(bloque)))
            except json.JSONDecodeError:
                continue
        if not productos:
            raise UnrecognizedStructure(f"{self.store_name}: no se encontraron productos schema.org")
        res = ExtractionResult()
        for p in productos:
            oferta = _primero(p.get("offers")) or {}
            url = oferta.get("url") or p.get("url") or ""
            nombre = (p.get("name") or "").strip()
            try:
                if not url or not nombre:
                    raise InvalidValue("sin URL o sin título")
                precio = parse_price(oferta.get("price", oferta.get("lowPrice")))
                moneda = (oferta.get("priceCurrency") or "").strip().upper()
                if len(moneda) != 3:
                    raise InvalidValue("sin moneda")
                envio = None
                tarifa = (_primero(oferta.get("shippingDetails")) or {}).get("shippingRate") or {}
                if isinstance(tarifa, dict) and "value" in tarifa:
                    envio = parse_price(tarifa["value"], allow_zero=True)
            except InvalidValue as exc:
                res.warnings.append(f"{self.store_name}: listado descartado ({exc}; sin precio válido "
                                    f"o datos obligatorios): {url or nombre}"
                                    if "precio" in str(exc) else
                                    f"{self.store_name}: listado descartado ({exc}): {url or nombre}")
                continue
            atributos = {a.get("name"): str(a.get("value")) for a in (p.get("additionalProperty") or [])
                         if isinstance(a, dict) and a.get("name") and a.get("value") is not None}
            res.listings.append(NormalizedListing(
                store=self.store_name, url=url, title=nombre, price=precio, currency=moneda,
                checked_at=checked_at, availability=parse_availability(oferta.get("availability")),
                shipping=envio, image=_primero(p.get("image")) or "", attributes=atributos))
        return res


class BrowserExtractor(JsonLdHtmlExtractor):
    """Misma lectura, pero la página se obtiene renderizada en un navegador (requiere JavaScript)."""
    def __init__(self, store_name, renderer):
        super().__init__(store_name, fetch=renderer)


def extractor_for(*, name, requires_javascript, renderer=None, fetch=None) -> Extractor:
    if requires_javascript:
        return BrowserExtractor(name, renderer=renderer)
    return JsonLdHtmlExtractor(name, fetch=fetch)


class _Microdatos(HTMLParser):
    """Lee og:* y los microdatos itemprop del bloque Offer principal."""
    def __init__(self):
        super().__init__()
        self.og, self.offer, self._en_offer, self._prof = {}, {}, False, 0
        self.h1 = None
        self._en_h1 = False
        self.suelto = {}

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "meta" and (a.get("property") or "").startswith("og:"):
            self.og.setdefault(a["property"], a.get("content") or "")
        if a.get("itemtype", "").lower().endswith("schema.org/offer") and not self.offer.get("_visto"):
            self._en_offer, self._prof, self.offer["_visto"] = True, 0, True
        elif self._en_offer and tag not in ("meta", "link", "img", "br", "input"):
            self._prof += 1
        if a.get("itemprop") in ("price", "priceCurrency", "availability"):
            # Con bloque Offer se toma el suyo; sin él (p. ej. Magento), el primero de la página.
            if self._en_offer or not self.offer.get("_visto"):
                self.suelto.setdefault(a["itemprop"], a.get("content") or a.get("href") or "")
            if self._en_offer:
                self.offer.setdefault(a["itemprop"], a.get("content") or a.get("href") or "")
        if a.get("itemprop") == "name" and self.h1 is None and tag in ("h1", "span"):
            self._en_h1, self.h1 = True, ""

    def handle_endtag(self, tag):
        if self._en_offer and tag not in ("meta", "link", "img", "br", "input"):
            if self._prof == 0:
                self._en_offer = False
            else:
                self._prof -= 1
        if tag in ("h1", "span"):
            self._en_h1 = False

    def handle_data(self, data):
        if self._en_h1:
            self.h1 += data


class MicrodataHtmlExtractor(Extractor):
    """Tiendas que publican el producto con microdatos y Open Graph en lugar de JSON-LD (p. ej. Magento)."""
    def __init__(self, store_name, fetch=None):
        self.store_name, self.fetch = store_name, fetch

    def extract(self, url, checked_at) -> ExtractionResult:
        return self.parse(self.fetch(url), checked_at=checked_at)

    def parse(self, html, checked_at) -> ExtractionResult:
        import html as _html
        lector = _Microdatos()
        lector.feed(html or "")
        og = lector.og
        o = lector.offer if lector.offer.get("price") else lector.suelto
        if not o.get("price"):
            raise UnrecognizedStructure(f"{self.store_name}: la página no publica un precio en microdatos")
        try:
            precio = parse_price(o.get("price"))
        except InvalidValue as exc:
            raise UnrecognizedStructure(f"{self.store_name}: precio no válido ({exc})") from exc
        titulo = _html.unescape((lector.h1 or og.get("og:title") or "").strip())
        url = og.get("og:url") or ""
        if not titulo or not url:
            raise UnrecognizedStructure(f"{self.store_name}: falta título o URL canónica")
        moneda = (o.get("priceCurrency") or "").strip().upper()
        if len(moneda) != 3:
            raise UnrecognizedStructure(f"{self.store_name}: sin moneda")
        return ExtractionResult(listings=[NormalizedListing(
            store=self.store_name, url=url, title=titulo, price=precio, currency=moneda, checked_at=checked_at,
            availability=parse_availability(o.get("availability")), image=og.get("og:image") or "")])
