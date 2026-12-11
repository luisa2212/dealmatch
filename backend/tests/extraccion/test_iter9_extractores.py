"""Iteración 9 — Extractores, cumplimiento RNF-10 e ingesta (docs/tdd/04 §1, T-EXT-001…033).
Todo con fixtures locales: ninguna prueba sale a la red."""
import ast
import datetime as dt
from decimal import Decimal
from pathlib import Path

import pytest

from apps.extraction.base import Extractor, ExtractionResult, UnrecognizedStructure
from apps.extraction.dataset import CsvDatasetExtractor
from apps.extraction.html import BrowserExtractor, JsonLdHtmlExtractor, extractor_for
from apps.extraction.listing import NormalizedListing
from apps.extraction.politeness import PoliteClient, Response, StopStore

FIX = Path(__file__).parent / "fixtures"
CUANDO = dt.datetime(2026, 12, 1, 12, 0, tzinfo=dt.timezone.utc)


def html(nombre):
    return (FIX / nombre).read_text(encoding="utf-8")


# ---------- 1.1 Contrato del adaptador ----------

def test_T_EXT_001_todos_los_extractores_comparten_interfaz():
    for cls in (JsonLdHtmlExtractor, BrowserExtractor, CsvDatasetExtractor):
        assert issubclass(cls, Extractor)
    r = JsonLdHtmlExtractor(store_name="Tienda A").parse(html("tienda_a.html"), checked_at=CUANDO)
    assert isinstance(r, ExtractionResult)
    assert all(isinstance(x, NormalizedListing) for x in r.listings)


def test_T_EXT_002_extractores_no_importan_orm_ni_escriben_bd():
    carpeta = Path(__file__).resolve().parents[2] / "apps" / "extraction"
    for nombre in ["base.py", "listing.py", "html.py", "dataset.py", "politeness.py"]:
        arbol = ast.parse((carpeta / nombre).read_text())
        modulos = set()
        for n in ast.walk(arbol):
            if isinstance(n, ast.ImportFrom) and n.module:
                modulos.add(n.module)
            elif isinstance(n, ast.Import):
                modulos.update(a.name for a in n.names)
        prohibidos = {m for m in modulos if m.startswith(("django.db", "apps.")) or m.endswith(".models")}
        assert not prohibidos, f"{nombre} importa {prohibidos}"


def test_T_EXT_003_listado_normalizado_trae_campos_obligatorios():
    l = JsonLdHtmlExtractor(store_name="Tienda A").parse(html("tienda_a.html"), checked_at=CUANDO).listings[0]
    assert (l.store, l.url, l.title) == ("Tienda A", "https://tiendaa.example/p/telefono-x-128", "Teléfono X 128 GB Negro")
    assert l.price == Decimal("799.00") and isinstance(l.price, Decimal)
    assert l.currency == "USD" and l.checked_at == CUANDO
    assert l.image == "https://tiendaa.example/img/x128.jpg"
    assert l.attributes == {"Capacidad": "128 GB", "Color": "Negro"}
    assert l.origin == "scraping"


def test_T_EXT_004_lista_dorada_tienda_a():
    r = JsonLdHtmlExtractor(store_name="Tienda A").parse(html("tienda_a.html"), checked_at=CUANDO)
    dorada = [("https://tiendaa.example/p/telefono-x-128", Decimal("799.00"), "in_stock", Decimal("0.00")),
              ("https://tiendaa.example/p/telefono-x-256", Decimal("1099.50"), "unknown", None)]
    assert [(l.url, l.price, l.availability, l.shipping) for l in r.listings] == dorada


def test_T_EXT_005_tienda_con_javascript_usa_navegador():
    llamadas = []

    def render(url):
        llamadas.append(url)
        return html("tienda_b_renderizada.html")

    ext = extractor_for(name="Tienda B", requires_javascript=True, renderer=render)
    assert isinstance(ext, BrowserExtractor)
    r = ext.extract("https://tiendab.example/telefonos", checked_at=CUANDO)
    assert llamadas == ["https://tiendab.example/telefonos"]
    assert r.listings[0].price == Decimal("779.00")


def test_T_EXT_006_tienda_sin_javascript_no_inicia_navegador():
    def render(url):
        raise AssertionError("no debe iniciarse el navegador")

    ext = extractor_for(name="Tienda A", requires_javascript=False, renderer=render,
                        fetch=lambda url: html("tienda_a.html"))
    assert isinstance(ext, JsonLdHtmlExtractor)
    assert len(ext.extract("https://tiendaa.example/telefonos", checked_at=CUANDO).listings) == 2


def test_T_EXT_007_listado_sin_precio_se_descarta_con_advertencia():
    r = JsonLdHtmlExtractor(store_name="Tienda A").parse(html("tienda_a.html"), checked_at=CUANDO)
    assert len(r.listings) == 2
    assert len(r.warnings) == 1 and "precio" in r.warnings[0].lower()
    assert "telefono-x-512" in r.warnings[0]


def test_T_EXT_008_sin_disponibilidad_es_desconocida_nunca_agotado():
    r = JsonLdHtmlExtractor(store_name="Tienda A").parse(html("tienda_a.html"), checked_at=CUANDO)
    assert r.listings[1].availability == "unknown"


def test_T_EXT_009_sin_envio_es_no_informado_no_cero():
    r = JsonLdHtmlExtractor(store_name="Tienda A").parse(html("tienda_a.html"), checked_at=CUANDO)
    assert r.listings[1].shipping is None
    assert r.listings[0].shipping == Decimal("0.00")


def test_T_EXT_010_estructura_cambiada_falla_con_error_tipado():
    with pytest.raises(UnrecognizedStructure):
        JsonLdHtmlExtractor(store_name="Tienda A").parse(html("tienda_a_roto.html"), checked_at=CUANDO)


def test_dataset_csv_mismo_formato_y_mismas_exigencias():
    """Una sola captura puede venir de un dataset: mismas reglas RN-2/RNF-09 que el scraping."""
    r = CsvDatasetExtractor(source="dataset-demo.csv").parse(html("dataset.csv"))
    assert len(r.listings) == 1 and r.listings[0].origin == "dataset"
    l = r.listings[0]
    assert (l.store, l.price, l.shipping, l.availability) == ("Tienda C", Decimal("749.00"), Decimal("5.00"), "in_stock")
    assert l.checked_at == dt.datetime(2026, 11, 30, 10, 0, tzinfo=dt.timezone.utc)
    assert len(r.warnings) == 2  # sin precio; sin fecha de consulta


def test_dataset_csv_sin_columnas_obligatorias_falla_tipado():
    with pytest.raises(UnrecognizedStructure):
        CsvDatasetExtractor(source="x.csv").parse("nombre,valor\nA,1\n")


# ---------- 1.2 Cumplimiento y límites técnicos (RNF-10) ----------

class Reloj:
    def __init__(self):
        self.t = 0.0
        self.pausas = []

    def now(self):
        return self.t

    def sleep(self, s):
        self.pausas.append(s)
        self.t += s


def transporte(status=200, cuerpo="ok", registro=None):
    def _t(url, headers):
        if registro is not None:
            registro.append((url, headers))
        return Response(status=status, text=cuerpo)
    return _t


def test_T_EXT_021_respeta_pausa_minima_entre_solicitudes():
    reloj = Reloj()
    c = PoliteClient(transport=transporte(), delay_seconds=2, max_requests=10,
                     user_agent="DealMatchBot/0.1", clock=reloj.now, sleep=reloj.sleep)
    for i in range(3):
        c.get(f"https://t.example/p/{i}")
    assert reloj.pausas == [2, 2]


def test_T_EXT_022_no_supera_maximo_de_solicitudes():
    registro = []
    c = PoliteClient(transport=transporte(registro=registro), delay_seconds=0, max_requests=2,
                     user_agent="DealMatchBot/0.1")
    c.get("https://t.example/1")
    c.get("https://t.example/2")
    with pytest.raises(StopStore):
        c.get("https://t.example/3")
    assert len(registro) == 2


def test_T_EXT_023_ruta_prohibida_por_robots_no_se_solicita():
    registro = []
    robots = "User-agent: *\nDisallow: /carrito\n"
    c = PoliteClient(transport=transporte(registro=registro), delay_seconds=0, max_requests=5,
                     user_agent="DealMatchBot/0.1", robots_txt=robots)
    assert c.allowed("https://t.example/telefonos")
    assert c.get("https://t.example/carrito/1") is None
    assert registro == []


@pytest.mark.parametrize("status", [429, 503])
def test_T_EXT_024_429_503_detienen_la_tienda_sin_reintentos(status):
    registro = []
    c = PoliteClient(transport=transporte(status=status, registro=registro), delay_seconds=0,
                     max_requests=5, user_agent="DealMatchBot/0.1")
    with pytest.raises(StopStore):
        c.get("https://t.example/1")
    assert len(registro) == 1


def test_T_EXT_025_agente_de_usuario_configurable_y_honesto():
    registro = []
    c = PoliteClient(transport=transporte(registro=registro), delay_seconds=0, max_requests=5,
                     user_agent="DealMatchBot/0.1 (+demo)")
    c.get("https://t.example/1")
    assert registro[0][1]["User-Agent"] == "DealMatchBot/0.1 (+demo)"
    with pytest.raises(ValueError):
        PoliteClient(transport=transporte(), delay_seconds=0, max_requests=1, user_agent="")
