"""Tiendas Shopify (Multimax, Titan, Arrocha): ficha pública /products/<handle>.js (precio en centavos)."""
import datetime as dt
from decimal import Decimal
from pathlib import Path

import pytest

from apps.extraction.base import UnrecognizedStructure
from apps.extraction.shopify import ShopifyProductExtractor, product_json_url

FIX = Path(__file__).parent / "fixtures"
CUANDO = dt.datetime(2026, 12, 1, 12, 0, tzinfo=dt.timezone.utc)


def test_url_de_ficha_json():
    assert product_json_url("https://www.multimax.net", "tcl-75c6k") == "https://www.multimax.net/products/tcl-75c6k.js"


def test_precio_en_centavos_a_decimal_exacto_y_disponibilidad_de_la_tienda():
    ext = ShopifyProductExtractor("Multimax", base_url="https://www.multimax.net")
    l = ext.parse((FIX / "shopify_producto.js").read_text(), handle="tcl-75c6k", checked_at=CUANDO).listings[0]
    assert l.price == Decimal("769.97") and l.currency == "USD"
    assert l.availability == "out_of_stock"  # lo informa la tienda
    assert l.url == "https://www.multimax.net/products/tcl-75c6k"
    assert l.image == "https://tiendas.example/cdn/shop/files/75c6k.png?v=1"
    assert l.title.startswith("Televisor TCL 75C6K")


def test_variante_concreta():
    ext = ShopifyProductExtractor("Arrocha", base_url="https://www.arrocha.com")
    l = ext.parse((FIX / "shopify_variantes.js").read_text(), handle="iluminador-skin-glow", variant=2,
                  checked_at=CUANDO).listings[0]
    assert (l.price, l.availability, l.title) == (Decimal("10.50"), "out_of_stock", "Iluminador Skin Glow Sun")
    assert l.url == "https://www.arrocha.com/products/iluminador-skin-glow?variant=2"


def test_variante_inexistente_falla_tipado():
    ext = ShopifyProductExtractor("Arrocha", base_url="https://www.arrocha.com")
    with pytest.raises(UnrecognizedStructure):
        ext.parse((FIX / "shopify_variantes.js").read_text(), handle="x", variant=99, checked_at=CUANDO)


def test_transporte_codifica_urls_con_caracteres_no_ascii():
    from unittest import mock

    from apps.extraction import collect
    vistas = []

    class R:
        status = 200

        def read(self):
            return b"{}"

        def __enter__(self):
            return self

        def __exit__(self, *a):
            return False

    def abrir(req, timeout):
        vistas.append(req.full_url)
        return R()

    with mock.patch("urllib.request.urlopen", side_effect=abrir):
        collect.urllib_transport("https://t.example/products/tv-ƒ-55\".js", {"User-Agent": "x"})
    assert vistas == ["https://t.example/products/tv-%C6%92-55%22.js"]
