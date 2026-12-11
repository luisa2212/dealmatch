"""Iteración 10 — Fuentes reales de la demo (Panamá): datasets ACODECO, páginas de producto
y plan de captura curado (D-01 = captura única; D-15 = 25 productos por categoría, ≥2 tiendas).
Todo con fixtures locales: ninguna prueba sale a la red."""
import datetime as dt
import json
from decimal import Decimal
from pathlib import Path
from unittest import mock

import pytest
from django.core.management import call_command

from apps.catalog.models import Category, Product
from apps.comparison.models import ProductMatch
from apps.extraction.base import UnrecognizedStructure
from apps.extraction.dataset import AcodecoCabamedExtractor, AcodecoCbaExtractor, decode_mixed
from apps.extraction.html import MicrodataHtmlExtractor
from apps.extraction.ingest import ingest_listings
from apps.extraction.listing import NormalizedListing
from apps.extraction.plan import apply_plan_limits
from apps.extraction.politeness import Response
from apps.offers.models import Offer
from apps.price_history.models import PriceRecord
from tests.dominio.fixtures import asociar, categoria, oferta, producto, tienda

FIX = Path(__file__).parent / "fixtures"
CABAMED_URL = "https://www.datosabiertos.gob.pa/dataset/precios-de-medicamentos-de-cabamed-septiembre-2019"
CBA_URL = "https://www.datosabiertos.gob.pa/dataset/acodeco-precios-de-productos-de-cba-2022"
CUANDO = dt.datetime(2026, 12, 1, 12, 0, tzinfo=dt.timezone.utc)


# ---------- Decodificación: los CSV de ACODECO mezclan latin-1 y cp850 ----------

def test_decode_mixed_repara_tildes_de_ambas_codificaciones():
    assert decode_mixed("Azúcar Morena".encode("cp850")) == "Azúcar Morena"
    assert decode_mixed("PAN DE AZÚCAR".encode("latin-1")) == "PAN DE AZÚCAR"
    assert decode_mixed("Coclé".encode("latin-1")) == "Coclé"


# ---------- CABAMED (medicamentos, CC0) ----------

def test_cabamed_normaliza_farmacia_producto_fecha_y_enlace():
    ext = AcodecoCabamedExtractor(path=FIX / "cabamed_muestra.csv", dataset_url=CABAMED_URL,
                                  items=[{"product": "med-tylenol-500", "principio": "Paracetamol 500mg Tableta",
                                          "marca": "Tylenol"}])
    r = ext.extract()
    assert [(l.store, l.price) for l in r.listings] == [("Farmacia Don Bosco (Coclé)", Decimal("0.15")),
                                                         ("Farmacia Metro (Chiriquí)", Decimal("0.18"))]
    l = r.listings[0]
    assert l.origin == "dataset" and l.currency == "USD" and l.product_ref == "med-tylenol-500"
    assert l.checked_at.date() == dt.date(2019, 9, 18) and l.checked_at.tzinfo is not None
    assert l.url.startswith(CABAMED_URL + "?") and "producto=med-tylenol-500" in l.url
    assert l.availability == "unknown" and l.shipping is None  # RN-7 y RN-8: el dataset no lo informa
    assert any("sin precio" in w for w in r.warnings)            # la fila sin precio no se inventa


def test_cabamed_filtra_por_farmacias_elegidas():
    ext = AcodecoCabamedExtractor(path=FIX / "cabamed_muestra.csv", dataset_url=CABAMED_URL,
                                  items=[{"product": "x", "principio": "Paracetamol 500mg Tableta", "marca": "Tylenol"}],
                                  stores=["Farmacia Metro (Chiriquí)"])
    assert [l.store for l in ext.extract().listings] == ["Farmacia Metro (Chiriquí)"]


# ---------- Canasta Básica (supermercados, CC-BY): varios meses = historial real ----------

def test_cba_un_listado_por_mes_y_supermercado_sin_celdas_vacias():
    ext = AcodecoCbaExtractor(files=[{"path": FIX / "cba_muestra_2022-01.csv", "month": "2022-01"},
                                     {"path": FIX / "cba_muestra_2022-02.csv", "month": "2022-02"}],
                              dataset_url=CBA_URL, stores=["REY CHANIS", "SUPER 99 LOS ANDES"],
                              items=[{"product": "sup-arroz", "producto": "Arroz de Primera"},
                                     {"product": "sup-azucar", "producto": "Azúcar Morena"}])
    r = ext.extract()
    trio = sorted((l.store, l.product_ref, l.checked_at.month, l.price) for l in r.listings)
    assert trio == [
        ("Rey Chanis", "sup-arroz", 1, Decimal("0.55")), ("Rey Chanis", "sup-arroz", 2, Decimal("0.55")),
        ("Rey Chanis", "sup-azucar", 1, Decimal("0.45")), ("Rey Chanis", "sup-azucar", 2, Decimal("0.45")),
        ("Super 99 Los Andes", "sup-arroz", 1, Decimal("0.52")), ("Super 99 Los Andes", "sup-arroz", 2, Decimal("0.54")),
    ]
    # Mismo enlace en todos los meses: así el historial se acumula sobre la misma oferta.
    urls = {l.url for l in r.listings if l.store == "Super 99 Los Andes"}
    assert len(urls) == 1


def test_cba_producto_inexistente_es_advertencia_no_error():
    ext = AcodecoCbaExtractor(files=[{"path": FIX / "cba_muestra_2022-01.csv", "month": "2022-01"}],
                              dataset_url=CBA_URL, stores=["REY CHANIS"],
                              items=[{"product": "sup-x", "producto": "Producto que no existe"}])
    r = ext.extract()
    assert r.listings == [] and any("no aparece" in w for w in r.warnings)


# ---------- Página de producto con microdatos (tiendas sin JSON-LD de producto) ----------

def test_microdatos_lee_titulo_precio_imagen_y_enlace():
    r = MicrodataHtmlExtractor("Tienda M").parse((FIX / "pagina_microdatos.html").read_text(), checked_at=CUANDO)
    l = r.listings[0]
    assert (l.title, l.price, l.currency) == ("8H Matte Liquid Lipstick 01", Decimal("4.79"), "USD")
    assert l.url == "https://tiendam.example/8h-matte-liquid-lipstick-01-230247"
    assert l.image == "https://tiendam.example/media/p/230247.jpg"
    assert l.availability == "unknown"  # la página no lo informa: nunca "agotado"


def test_microdatos_sin_precio_falla_tipado():
    with pytest.raises(UnrecognizedStructure):
        MicrodataHtmlExtractor("Tienda M").parse((FIX / "pagina_sin_precio.html").read_text(), checked_at=CUANDO)


# ---------- Ingesta curada: la coincidencia la decide el plan revisado, no la heurística ----------

@pytest.mark.django_db
def test_ingesta_curada_aprueba_manual_y_toma_imagen():
    A = tienda("Tienda A")
    p = producto("Labial 8H Matte 01")
    l = NormalizedListing(store="Tienda A", url="https://tiendaa.example/p/1", title="Essence 8H Matte Liquid Lipstick 01",
                          price=Decimal("4.79"), currency="USD", checked_at=CUANDO,
                          image="https://tiendaa.example/i/1.jpg", product_ref="mk-1")
    stats = ingest_listings(A, [l], curated={"mk-1": p})
    m = ProductMatch.objects.get()
    assert (m.product, m.status, m.decided_manually) == (p, "approved", True)
    assert "plan de captura" in m.reason
    assert [i.url for i in p.images.all()] == ["https://tiendaa.example/i/1.jpg"]
    assert stats["nuevos"] == 1


@pytest.mark.django_db
def test_ingesta_curada_ref_desconocida_es_error_y_no_crea_oferta():
    A = tienda("Tienda A")
    l = NormalizedListing(store="Tienda A", url="https://tiendaa.example/p/1", title="X", price=Decimal("1.00"),
                          currency="USD", checked_at=CUANDO, product_ref="no-existe")
    stats = ingest_listings(A, [l], curated={})
    assert stats["errores"] == 1 and Offer.objects.count() == 0


# ---------- Límites del plan (D-15): 25 por categoría y al menos 2 tiendas ----------

@pytest.mark.django_db
def test_limites_desactivan_sin_borrar():
    cat = categoria()
    A, B = tienda("Tienda A"), tienda("Tienda B")
    con_dos = []
    for i in range(3):
        p = producto(f"Producto {i}", cat=cat)
        asociar(oferta(A, f"{10 + i}.00", url=f"https://tiendaa.example/p/{i}"), p)
        asociar(oferta(B, f"{11 + i}.00", url=f"https://tiendab.example/p/{i}"), p)
        con_dos.append(p)
    solo_una = producto("Producto sola", cat=cat)
    asociar(oferta(A, "9.00", url="https://tiendaa.example/p/sola"), solo_una)

    informe = apply_plan_limits(max_per_category=2, min_stores=2)
    activos = set(Product.objects.filter(is_active=True))
    assert activos == {con_dos[0], con_dos[1]}
    assert Product.objects.count() == 4  # baja lógica, nada se borra
    assert informe[cat.name] == {"activos": 2, "sin_tiendas_suficientes": 1, "sobrantes": 1}


# ---------- Comando de captura con fuentes reales (fixtures) ----------

@pytest.mark.django_db
def test_capturar_plan_cba_crea_categorias_productos_e_historial(tmp_path):
    cfg = tmp_path / "plan.json"
    cfg.write_text(json.dumps({
        "user_agent": "DealMatchBot/0.1 (+demo)",
        "categories": ["Supermercado"], "exclusive_categories": True,
        "limits": {"max_products_per_category": 25, "min_stores_per_product": 2},
        "products": [{"ref": "sup-arroz", "name": "Arroz de Primera (1 Libra)", "category": "Supermercado"},
                     {"ref": "sup-azucar", "name": "Azúcar Morena (1 Libra)", "category": "Supermercado"}],
        "sources": [{"type": "acodeco_cba", "dataset_url": CBA_URL,
                     "files": [{"path": str(FIX / "cba_muestra_2022-01.csv"), "month": "2022-01"},
                               {"path": str(FIX / "cba_muestra_2022-02.csv"), "month": "2022-02"}],
                     "stores": ["REY CHANIS", "SUPER 99 LOS ANDES"],
                     "items": [{"product": "sup-arroz", "producto": "Arroz de Primera"},
                               {"product": "sup-azucar", "producto": "Azúcar Morena"}]}]}))
    call_command("capturar", config=str(cfg))

    sup = Category.objects.get(name="Supermercado")
    assert set(Category.objects.filter(is_active=True)) == {sup}
    assert Category.objects.filter(is_active=False).count() == 5  # las iniciales quedan, desactivadas
    arroz = Product.objects.get(name="Arroz de Primera (1 Libra)")
    assert arroz.is_active and arroz.category == sup
    o = Offer.objects.get(store__name="Super 99 Los Andes", match__product=arroz)
    assert o.source == "dataset" and o.current_price == Decimal("0.54")
    assert [r.price for r in PriceRecord.objects.filter(offer=o)] == [Decimal("0.52"), Decimal("0.54")]
    # Azúcar solo está en una de las dos tiendas: no cumple D-15 y queda inactivo.
    assert not Product.objects.get(name="Azúcar Morena (1 Libra)").is_active


@pytest.mark.django_db
def test_capturar_web_curado_respeta_robots_y_agente(tmp_path):
    pagina = (FIX / "pagina_microdatos.html").read_text()
    pedidas = []

    def transporte(url, headers):
        pedidas.append((url, headers["User-Agent"]))
        if url.endswith("/robots.txt"):
            return Response(200, "User-agent: *\nDisallow: /checkout/\n")
        return Response(200, pagina)

    cfg = tmp_path / "plan.json"
    cfg.write_text(json.dumps({
        "user_agent": "DealMatchBot/0.1 (+demo)",
        "products": [{"ref": "mk-1", "name": "Labial 8H Matte 01", "category": "Maquillaje"}],
        "sources": [{"type": "web", "extractor": "microdata",
                     "store": {"name": "Tienda M", "base_url": "https://tiendam.example", "request_delay_seconds": 0},
                     "items": [{"url": "https://tiendam.example/8h-matte-liquid-lipstick-01-230247", "product": "mk-1"},
                               {"url": "https://tiendam.example/checkout/cart", "product": "mk-1"}]}]}))
    with mock.patch("apps.extraction.collect.urllib_transport", side_effect=transporte):
        call_command("capturar", config=str(cfg))

    assert all(ua == "DealMatchBot/0.1 (+demo)" for _, ua in pedidas)
    assert not any("/checkout/" in u for u, _ in pedidas)  # bloqueada por robots: ni se pide
    o = Offer.objects.get()
    assert (o.current_price, o.source, o.match.product.name, o.match.status) == (
        Decimal("4.79"), "scraping", "Labial 8H Matte 01", "approved")


def test_microdatos_sin_bloque_offer_como_magento():
    """Estructura real de Aliss: meta itemprop=price sin itemscope Offer, nombre en un span."""
    r = MicrodataHtmlExtractor("Tienda M").parse((FIX / "pagina_magento.html").read_text(), checked_at=CUANDO)
    l = r.listings[0]
    assert (l.title, l.price, l.currency) == ("8H Matte Liquid Lipstick 01", Decimal("4.79"), "USD")
