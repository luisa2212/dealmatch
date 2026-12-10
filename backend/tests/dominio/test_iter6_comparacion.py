"""Iteración 6 — Comparación y "Mejor precio" (docs/tdd/02 §6, T-CMP-001…014).
T-CMP-011/012/013 dependen de D-03, D-04 y D-02 (09_DECISIONES): quedan bloqueadas."""
import pytest

from apps.comparison.service import card_summary, compare

from .fixtures import D, asociar, escenario_p1, oferta, producto, tienda

pytestmark = pytest.mark.django_db


def mejor(res):
    return [o for o in res["offers"] if o["is_best_price"]]


def test_T_CMP_001_mejor_precio_es_tienda_b():
    p1, _ = escenario_p1()
    (b,) = mejor(compare(p1))
    assert (b["store"]["name"], b["price"], b["currency"]) == ("Tienda B", "779.00", "USD")


def test_T_CMP_002_pendiente_mas_barata_no_se_destaca():
    p1, o = escenario_p1()
    assert o["C"].pk not in {x["id"] for x in mejor(compare(p1))}


def test_T_CMP_003_rechazada_mas_barata_no_se_destaca():
    p1, _ = escenario_p1()
    asociar(oferta(tienda("Tienda R"), "100.00"), p1, "rejected")
    assert mejor(compare(p1))[0]["store"]["name"] == "Tienda B"


def test_T_CMP_004_tienda_inactiva_no_se_destaca():
    p1, o = escenario_p1()
    assert o["D"].pk not in {x["id"] for x in compare(p1)["offers"]}


def test_T_CMP_005_todas_presentes_y_una_sola_marcada():
    p1, o = escenario_p1()
    res = compare(p1)
    assert {x["id"] for x in res["offers"]} == {o["A"].pk, o["B"].pk}
    assert len(mejor(res)) == 1


def test_T_CMP_006_una_sola_oferta_comparable_D10_provisional():
    p = producto()
    asociar(oferta(tienda("Tienda A"), "10.00"), p)
    res = compare(p)
    assert res["single_offer"] is True
    assert len(mejor(res)) == 1  # PROVISIONAL hasta D-10: BEST_PRICE_SINGLE_OFFER=True


def test_T_CMP_006_D10_configurable(settings):
    settings.BEST_PRICE_SINGLE_OFFER = False
    p = producto()
    asociar(oferta(tienda("Tienda A"), "10.00"), p)
    assert mejor(compare(p)) == []


def test_T_CMP_007_sin_ofertas_comparables():
    res = compare(producto())
    assert res["offers"] == [] and res["best_offer_id"] is None


def test_T_CMP_008_no_suma_envio_solo_a_una():
    p3 = producto("Licuadora Y 600 W")
    a = asociar(oferta(tienda("Tienda A"), "50.00", shipping_cost="10.00"), p3).offer
    asociar(oferta(tienda("Tienda B"), "55.00"), p3)
    res = compare(p3)
    assert res["basis"] == "precio_publicado" and res["charges_may_not_be_included"] is True
    assert res["best_offer_id"] == a.pk  # 50 < 55, sin sumar el envío solo a A


def test_T_CMP_009_ambas_con_envio_claro_usa_precio_mas_envio():
    p3 = producto("Licuadora Y 600 W")
    asociar(oferta(tienda("Tienda A"), "50.00", shipping_cost="10.00"), p3)
    b = asociar(oferta(tienda("Tienda B"), "55.00", shipping_cost="1.00"), p3).offer
    res = compare(p3)
    assert res["basis"] == "precio_mas_envio" and res["best_offer_id"] == b.pk
    assert next(o for o in res["offers"] if o["id"] == b.pk)["comparable_total"] == "56.00"


def test_T_CMP_010_moneda_distinta_no_compite():
    p = producto()
    asociar(oferta(tienda("Tienda A"), "799.00"), p)
    e = asociar(oferta(tienda("Tienda E"), "5.00", currency="EUR"), p).offer
    res = compare(p)
    fila = next(o for o in res["offers"] if o["id"] == e.pk)
    assert fila["comparable"] is False and res["best_offer_id"] != e.pk


@pytest.mark.skip(reason="PENDIENTE-DECISIÓN D-03: desempate de precios iguales")
def test_T_CMP_011_empate():
    ...


@pytest.mark.skip(reason="PENDIENTE-DECISIÓN D-04: ¿'agotado' puede ser Mejor precio?")
def test_T_CMP_012_agotado():
    ...


@pytest.mark.skip(reason="PENDIENTE-DECISIÓN D-02: umbral de precio desactualizado")
def test_T_CMP_013_antiguedad():
    ...


def test_T_CMP_014_resumen_para_tarjeta():
    p1, _ = escenario_p1()
    s = card_summary(p1)
    assert (s["min_price"], s["currency"], s["store_count"]) == ("779.00", "USD", 2)
    vacio = card_summary(producto("Sin ofertas"))
    assert vacio["min_price"] is None and vacio["store_count"] == 0
