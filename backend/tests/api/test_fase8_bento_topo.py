"""Fase 8 — bento 3×2 con escenario del topo (docs/design/BENTO_ESCENARIO_TOPO.md).
Cada tarjeta de categoría muestra miniaturas reales, el precio de entrada y el ahorro máximo:
todo calculado en el backend con el mismo servicio de comparación (nunca inventado en la interfaz)."""
import pytest
from django.test import Client

from apps.catalog.models import ProductImage
from tests.dominio.fixtures import asociar, escenario_p1, oferta, producto, tienda

pytestmark = pytest.mark.django_db


def _cat(filas, cat_id):
    return next(c for c in filas if c["id"] == cat_id)


def test_T_EB_110_categoria_trae_hasta_3_miniaturas_reales_con_imagen_primero():
    p1, _ = escenario_p1()
    ProductImage.objects.create(product=p1, url="https://cdn.example/p1.jpg")
    for i in range(4):
        p = producto(f"Extra {i}", cat=p1.category)
        ProductImage.objects.create(product=p, url=f"https://cdn.example/e{i}.jpg")
        asociar(oferta(tienda(f"T{i}"), "10.00", title=f"Extra {i}"), p)
    c = _cat(Client().get("/api/categories/").json()["results"], p1.category_id)
    assert 1 <= len(c["preview"]) <= 3
    assert all(set(x) == {"id", "name", "image"} for x in c["preview"])
    assert all(x["image"].startswith("https://cdn.example/") for x in c["preview"])


def test_T_EB_111_precio_de_entrada_es_el_mas_bajo_de_las_tarjetas():
    p1, _ = escenario_p1()                       # tarjeta de P1 = 779.00 (B, Mejor precio)
    p2 = producto("Cable USB", cat=p1.category)
    asociar(oferta(tienda("T9"), "12.50", title="Cable USB"), p2)
    c = _cat(Client().get("/api/categories/").json()["results"], p1.category_id)
    assert c["min_price"] == "12.50" and c["currency"] == "USD"


def test_T_EB_112_ahorro_maximo_real_entre_tiendas():
    p1, _ = escenario_p1()                       # comparables aprobadas: A=799, B=779 => 2.5 %
    c = _cat(Client().get("/api/categories/").json()["results"], p1.category_id)
    assert c["max_savings_pct"] == 3            # redondeado al entero más cercano


def test_T_EB_113_categoria_vacia_sin_inventar_datos():
    p1, _ = escenario_p1()
    vacia = next(c for c in Client().get("/api/categories/").json()["results"] if c["id"] != p1.category_id)
    assert vacia["preview"] == [] and vacia["min_price"] is None and vacia["max_savings_pct"] is None
