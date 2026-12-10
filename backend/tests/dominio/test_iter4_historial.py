"""Iteración 4 — Historial de precios (docs/tdd/02 §4, T-HIS-001…008).
T-HIS-003: D-09 pendiente; solo se exige lo que no depende de la decisión."""
from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError

from apps.comparison.models import ProductMatch
from apps.offers.services import record_observation
from apps.price_history.models import PriceRecord
from apps.price_history.services import build_series, product_history

from .fixtures import D, hace, producto, tienda

pytestmark = pytest.mark.django_db


def obs(store, url="https://a.example/p/1", **kw):
    datos = dict(store=store, listing_url=url, title="Teléfono X", price="100.00", currency="USD",
                 checked_at=hace(days=3))
    datos.update(kw)
    return record_observation(**datos)


def aprobar(oferta, prod):
    ProductMatch.objects.update_or_create(offer=oferta, defaults={"product": prod, "status": "approved"})


def test_T_HIS_001_ambos_registros_con_fecha_y_moneda():
    A = tienda("Tienda A")
    obs(A, price="100.00", checked_at=hace(days=2))
    o = obs(A, price="90.00", checked_at=hace(days=1))
    regs = list(o.price_records.order_by("checked_at").values_list("price", "currency"))
    assert regs == [(D("100.00"), "USD"), (D("90.00"), "USD")]
    assert all(r.checked_at for r in o.price_records.all())


def test_T_HIS_002_registro_historico_inmutable():
    A = tienda("Tienda A")
    o = obs(A, price="100.00", checked_at=hace(days=2))
    r = o.price_records.get()
    obs(A, price="90.00", checked_at=hace(days=1))
    r.refresh_from_db()
    assert r.price == D("100.00")
    r.price = D("1.00")
    with pytest.raises(ValidationError):
        r.save()


def test_T_HIS_003_mismo_precio_actualiza_ultima_consulta():
    A = tienda("Tienda A")
    obs(A, price="100.00", checked_at=hace(days=2))
    nueva = hace(hours=1)
    o = obs(A, price="100.00", checked_at=nueva)
    assert o.last_checked_at == nueva


def test_T_HIS_004_cada_registro_indica_su_tienda():
    p = producto()
    a = obs(tienda("Tienda A"), url="https://a.example/p/1")
    b = obs(tienda("Tienda B"), url="https://b.example/p/9")
    aprobar(a, p)
    aprobar(b, p)
    tiendas = {r["store"]["name"] for r in product_history(p)}
    assert tiendas == {"Tienda A", "Tienda B"}
    assert all("offer_id" in r for r in product_history(p))


def test_T_HIS_005_orden_ascendente_por_fecha():
    p = producto()
    A = tienda("Tienda A")
    o = obs(A, price="100.00", checked_at=hace(days=1))
    PriceRecord.objects.create(offer=o, price=D("120.00"), currency="USD", checked_at=hace(days=5))
    PriceRecord.objects.create(offer=o, price=D("110.00"), currency="USD", checked_at=hace(days=3))
    aprobar(o, p)
    fechas = [r["checked_at"] for r in product_history(p)]
    assert fechas == sorted(fechas) and len(fechas) == 3


def test_T_HIS_006_sin_puntos_sinteticos_en_huecos():
    base = hace(days=20)
    registros = [{"checked_at": base, "price": D("10")}, {"checked_at": base + timedelta(days=9), "price": D("8")}]
    serie = build_series(registros)
    assert [p["price"] for p in serie] == [D("10"), D("8")]


def test_T_HIS_007_producto_sin_historial_lista_vacia():
    assert product_history(producto()) == []


@pytest.mark.parametrize("estado", ["pending", "rejected"])
def test_T_HIS_008_coincidencia_no_aprobada_fuera_del_historial(estado):
    p = producto()
    o = obs(tienda("Tienda C"))
    ProductMatch.objects.create(offer=o, product=p, status=estado)
    assert product_history(p) == []
