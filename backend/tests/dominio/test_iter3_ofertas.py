"""Iteración 3 — Ofertas y precios (docs/tdd/02 §3, T-OFF-001…017)."""
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError

from apps.offers.models import Offer
from apps.offers.prices import normalize_price
from apps.offers.representation import offer_summary
from apps.offers.services import record_observation

from .fixtures import D, hace, producto, tienda

pytestmark = pytest.mark.django_db


@pytest.fixture
def A():
    return tienda("Tienda A")


def obs(store, **kw):
    datos = dict(store=store, listing_url="https://tiendaa.example/p/1", title="Teléfono X 128 GB Negro",
                 price="799.00", currency="USD", checked_at=hace(hours=2))
    datos.update(kw)
    return record_observation(**datos)


def test_T_OFF_001_precio_sin_tienda_se_rechaza():
    with pytest.raises(ValidationError):
        obs(None)


def test_T_OFF_002_precio_sin_listado_se_rechaza(A):
    with pytest.raises(ValidationError):
        obs(A, listing_url="")


def test_T_OFF_003_precio_sin_fecha_de_consulta_se_rechaza(A):
    with pytest.raises(ValidationError):
        obs(A, checked_at=None)


def test_T_OFF_004_precio_sin_moneda_se_rechaza(A):
    with pytest.raises(ValidationError):
        obs(A, currency="")


def test_T_OFF_005_moneda_por_defecto_usd(A):
    assert Offer._meta.get_field("currency").default == "USD"


def test_T_OFF_006_conserva_moneda_original(A):
    o = obs(A, currency="EUR", price="10.00")
    assert o.currency == "EUR" and o.current_price == D("10.00")


@pytest.mark.parametrize("malo", ["0", "-5", "abc", None, "", "NaN"])
def test_T_OFF_007_precio_no_positivo_o_no_numerico(A, malo):
    with pytest.raises(ValidationError):
        obs(A, price=malo)


@pytest.mark.parametrize("crudo", ["1,299.99", "$1299.99", "US$ 1,299.99", 1299.99])
def test_T_OFF_008_normalizacion_decimal_exacta(crudo):
    v = normalize_price(crudo)
    assert isinstance(v, Decimal) and v == Decimal("1299.99")


def test_T_OFF_009_disponibilidad_desconocida_nunca_agotado(A):
    o = obs(A, availability=None)
    assert o.availability == Offer.Availability.UNKNOWN
    assert offer_summary(o)["availability"] == "no_confirmado"


def test_T_OFF_010_agotado_declarado_por_tienda(A):
    s = offer_summary(obs(A, availability="out_of_stock"))
    assert s["availability"] == "agotado" and s["availability_source"] == "tienda"


def test_T_OFF_011_sin_envio_es_precio_publicado(A):
    s = offer_summary(obs(A))
    assert s["price_kind"] == "precio_publicado" and s["shipping_cost"] is None
    assert s["charges_may_not_be_included"] is True


def test_T_OFF_012_envio_claro_se_guarda_separado(A):
    o = obs(A, price="50.00", shipping_cost="10.00")
    assert o.current_price == D("50.00") and o.shipping_cost == D("10.00")


def test_T_OFF_012_envio_gratis_es_cero_no_error(A):
    o = obs(A, price="50.00", shipping_cost="0.00")
    assert o.shipping_cost == D("0.00")
    assert offer_summary(o)["shipping_cost"] == "0.00"


def test_T_OFF_012_envio_negativo_se_rechaza(A):
    with pytest.raises(ValidationError):
        obs(A, shipping_cost="-5.00")


def test_T_OFF_013_incluye_fecha_de_ultima_consulta(A):
    o = obs(A)
    s = offer_summary(o)
    assert s["checked_at"] == o.last_checked_at.isoformat() and s["price"] == "799.00"
    o.last_checked_at = None
    assert offer_summary(o)["price"] is None


@pytest.mark.parametrize("url", ["/p/1", "ftp://x.example/p", "javascript:alert(1)", "no es url"])
def test_T_OFF_014_url_externa_absoluta(A, url):
    with pytest.raises(ValidationError):
        obs(A, listing_url=url)


def test_T_OFF_015_tienda_inactiva_o_listado_retirado_no_vigente(A):
    o = obs(A)
    assert o.is_current()
    o.listing_removed = True
    assert not o.is_current()
    o.listing_removed = False
    A.deactivate()
    o.refresh_from_db()
    assert not o.is_current()
    assert o not in Offer.objects.current()


def test_T_OFF_016_nuevo_precio_actualiza_y_crea_historico(A):
    obs(A, price="100.00", checked_at=hace(days=2))
    o = obs(A, price="90.00", checked_at=hace(days=1))
    assert o.current_price == D("90.00")
    assert [r.price for r in o.price_records.order_by("checked_at")] == [D("100.00"), D("90.00")]


def test_T_OFF_017_misma_tienda_y_listado_no_duplica(A):
    a = obs(A)
    b = obs(A, listing_url="https://tiendaa.example/p/1/")
    assert a.pk == b.pk and Offer.objects.count() == 1
