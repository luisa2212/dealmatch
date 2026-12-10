"""Iteración 7 — Búsqueda y exploración (docs/tdd/02 §7, T-SRC-001…012)."""
import socket

import pytest
from django.core.exceptions import ValidationError

from apps.catalog.models import Category
from apps.catalog.search import CategoryUnavailable, explore_category, search_products

from .fixtures import asociar, categoria, oferta, producto, tienda

pytestmark = pytest.mark.django_db


@pytest.fixture
def cat():
    p1 = producto("Teléfono X", variant_attributes={"capacidad": "128 GB", "color": "Negro"})
    p3 = producto("Licuadora Y 600 W", categoria("Electrodomésticos"))
    p4 = producto("Teléfono Viejo", is_active=False)
    return {"P1": p1, "P3": p3, "P4": p4}


def ids(page):
    return [r["id"] for r in page["results"]]


def test_T_SRC_001_busqueda_por_nombre(cat):
    r = ids(search_products("teléfono"))
    assert cat["P1"].pk in r and cat["P3"].pk not in r


def test_T_SRC_002_palabras_clave(cat):
    assert cat["P1"].pk in ids(search_products("x negro"))


def test_T_SRC_003_mayusculas_y_sin_tilde(cat):
    assert cat["P1"].pk in ids(search_products("TELEFONO"))


def test_T_SRC_004_sin_resultados_no_es_error(cat):
    r = search_products("zzzz inexistente")
    assert r["results"] == [] and r["count"] == 0 and r["state"] == "sin_resultados"


@pytest.mark.parametrize("q", ["", "   ", None])
def test_T_SRC_005_consulta_vacia_se_rechaza(cat, q):
    with pytest.raises(ValidationError):
        search_products(q)


def test_T_SRC_006_desactivado_no_aparece(cat):
    assert cat["P4"].pk not in ids(search_products("viejo"))


def test_T_SRC_007_explorar_categoria_solo_sus_activos(cat):
    r = ids(explore_category(categoria("Electrodomésticos").pk))
    assert r == [cat["P3"].pk]


def test_T_SRC_008_categoria_desactivada_no_disponible(cat):
    c = categoria("Hogar y muebles")
    producto("Silla", c)
    c.deactivate()
    with pytest.raises(CategoryUnavailable):
        explore_category(c.pk)


def test_T_SRC_009_busqueda_sin_red_externa(cat, monkeypatch):
    def bloqueado(*a, **k):
        raise AssertionError("La búsqueda intentó salir a la red")
    monkeypatch.setattr(socket.socket, "connect", bloqueado)
    monkeypatch.setattr(socket, "create_connection", bloqueado)
    assert cat["P1"].pk in ids(search_products("telefono"))


def test_T_SRC_010_paginacion(cat):
    for i in range(45):
        producto(f"Teléfono Serie {i:02d}")
    p1 = search_products("telefono", page=1, page_size=20)
    p3 = search_products("telefono", page=3, page_size=20)
    assert len(p1["results"]) == 20 and p1["count"] == 46 and p1["num_pages"] == 3
    assert len(p3["results"]) == 6 and not set(ids(p1)) & set(ids(p3))


def test_T_SRC_010_tamano_de_pagina_acotado(cat):
    assert search_products("telefono", page_size=10_000)["page_size"] <= 50


def test_T_SRC_011_filtros_y_orden_tienen_efecto(cat):
    barato = producto("Teléfono Barato")
    asociar(oferta(tienda("Tienda A"), "100.00", url="https://a.example/1"), barato)
    asociar(oferta(tienda("Tienda B"), "500.00", url="https://b.example/1"), cat["P1"])
    asc = ids(search_products("telefono", ordering="price"))
    desc = ids(search_products("telefono", ordering="-price"))
    assert asc[:2] == [barato.pk, cat["P1"].pk] and desc[:2] == [cat["P1"].pk, barato.pk]
    electro = categoria("Electrodomésticos").pk
    assert ids(search_products("licuadora", category=electro)) == [cat["P3"].pk]
    assert ids(search_products("licuadora", category=categoria().pk)) == []
    with pytest.raises(ValidationError):
        search_products("telefono", ordering="desconocido")


@pytest.mark.parametrize("q", ["' OR 1=1 --", "%", "_", "100%_"])
def test_T_SRC_012_caracteres_especiales_literales(cat, q):
    assert search_products(q)["results"] == []
