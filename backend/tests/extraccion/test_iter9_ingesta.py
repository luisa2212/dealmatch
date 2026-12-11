"""Iteración 9 — Ingesta: listados normalizados → ofertas, historial y coincidencias (T-EXT-020, 030…033)."""
import datetime as dt
from decimal import Decimal

import pytest

from apps.comparison.models import ProductMatch
from apps.extraction.ingest import ingest_listings
from apps.extraction.listing import NormalizedListing
from apps.extraction.models import ExtractionRun
from apps.extraction.runner import run_stores
from apps.offers.models import Offer
from apps.price_history.models import PriceRecord
from tests.dominio.fixtures import producto, tienda

pytestmark = pytest.mark.django_db
CUANDO = dt.datetime(2026, 12, 1, 12, 0, tzinfo=dt.timezone.utc)


def listado(store="Tienda A", url="https://tiendaa.example/p/1", title="Teléfono X 128 GB Negro", price="799.00", **kw):
    return NormalizedListing(store=store, url=url, title=title, price=Decimal(price), currency="USD",
                             checked_at=CUANDO, **kw)


def test_T_EXT_030_ingesta_crea_oferta_historial_y_coincidencia():
    A = tienda("Tienda A")
    p1 = producto("Teléfono X", variant_attributes={"capacidad": "128 GB", "color": "Negro"})
    stats = ingest_listings(A, [listado()])
    o = Offer.objects.get()
    assert (o.store, o.current_price) == (A, Decimal("799.00"))
    assert PriceRecord.objects.filter(offer=o).count() == 1
    assert ProductMatch.objects.get(offer=o).product == p1
    assert stats == {"procesados": 1, "nuevos": 1, "actualizados": 0, "invalidos": 0, "errores": 0}


def test_T_EXT_031_listado_sin_canonico_confirmado_no_afecta_mejor_precio():
    A = tienda("Tienda A")
    producto("Teléfono X", variant_attributes={"capacidad": "128 GB", "color": "Negro"})
    ingest_listings(A, [listado(title="Teléfono X Negro")])  # capacidad sin confirmar
    m = ProductMatch.objects.get()
    assert m.status == ProductMatch.Status.PENDING


def test_T_EXT_032_error_a_mitad_no_deja_ofertas_a_medias_y_sigue_con_las_demas():
    A = tienda("Tienda A")
    malos = [listado(url="https://tiendaa.example/p/1"),
             listado(url="no-es-una-url"),
             listado(url="https://tiendaa.example/p/3", price="10.00")]
    stats = ingest_listings(A, malos)
    assert Offer.objects.count() == 2
    assert stats["errores"] == 1 and stats["nuevos"] == 2


def test_T_EXT_033_ingesta_idempotente():
    A = tienda("Tienda A")
    ingest_listings(A, [listado()])
    stats = ingest_listings(A, [listado()])
    assert Offer.objects.count() == 1
    assert PriceRecord.objects.count() == 1
    assert stats["nuevos"] == 0 and stats["actualizados"] == 1


def test_listado_de_otra_tienda_se_rechaza():
    A = tienda("Tienda A")
    stats = ingest_listings(A, [listado(store="Tienda Z")])
    assert Offer.objects.count() == 0 and stats["errores"] == 1


def test_ingesta_guarda_origen_de_la_captura():
    A = tienda("Tienda A")
    ingest_listings(A, [listado(origin="dataset")])
    assert Offer.objects.get().source == "dataset"


# ---------- Ejecución por tienda: política y aislamiento de fallos ----------

def test_T_EXT_020_tienda_no_permitida_se_omite_sin_solicitudes():
    E = tienda("Tienda E", extraction_allowed=False)
    llamadas = []
    runs = run_stores([E], collect=lambda s: llamadas.append(s) or [])
    assert llamadas == []
    assert runs[0].status == ExtractionRun.Status.SKIPPED_POLICY


def test_T_JOB_003_una_tienda_que_falla_no_detiene_a_las_demas():
    A, B, C = tienda("Tienda A"), tienda("Tienda B"), tienda("Tienda C")

    def collect(store):
        if store == C:
            raise ConnectionError("tiempo de espera agotado")
        return [listado(store=store.name, url=f"{store.base_url}/p/1")]

    runs = run_stores([A, B, C], collect=collect)
    estados = {r.store.name: r.status for r in runs}
    assert estados == {"Tienda A": "ok", "Tienda B": "ok", "Tienda C": "failed"}
    assert Offer.objects.count() == 2


def test_T_JOB_007_tiendas_inactivas_no_se_procesan():
    A = tienda("Tienda A", is_active=False)
    llamadas = []
    runs = run_stores([A], collect=lambda s: llamadas.append(s) or [])
    assert llamadas == [] and runs[0].status == ExtractionRun.Status.SKIPPED_INACTIVE
