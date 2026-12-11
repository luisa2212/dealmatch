"""Fase 7 — datos que pide el sistema de diseño Editorial Bento (docs/design/DESIGN.md §17).
- Bento de categorías: cada bloque muestra un dato útil (productos y precios comparados).
- Ofertas recientes: miniatura del producto y pastilla de ahorro solo si el backend marcó el Mejor precio."""
import pytest
from django.test import Client

from apps.catalog.models import Category, ProductImage
from tests.dominio.fixtures import escenario_p1

pytestmark = pytest.mark.django_db


def test_T_EB_101_categorias_con_conteo_de_productos_y_precios():
    p1, _ = escenario_p1()
    filas = Client().get("/api/categories/").json()["results"]
    tec = next(c for c in filas if c["id"] == p1.category_id)
    # A y B aprobadas y vigentes; C pendiente y D de tienda inactiva no cuentan.
    assert tec["product_count"] == 1 and tec["offer_count"] == 2
    vacia = next(c for c in filas if c["id"] != p1.category_id)
    assert vacia["product_count"] == 0 and vacia["offer_count"] == 0


def test_T_EB_102_conteo_ignora_productos_inactivos():
    p1, _ = escenario_p1()
    p1.is_active = False
    p1.save()
    tec = next(c for c in Client().get("/api/categories/").json()["results"] if c["id"] == p1.category_id)
    assert tec["product_count"] == 0 and tec["offer_count"] == 0


def test_T_EB_103_recientes_traen_imagen_y_mejor_precio_del_backend():
    p1, o = escenario_p1()
    ProductImage.objects.create(product=p1, url="https://cdn.example/p1.jpg")
    filas = {f["id"]: f for f in Client().get("/api/offers/recent/").json()["results"]}
    assert filas[o["A"].pk]["product"]["image"] == "https://cdn.example/p1.jpg"
    assert filas[o["B"].pk]["is_best_price"] is True     # B = 779, la más baja aprobada
    assert filas[o["A"].pk]["is_best_price"] is False


def test_T_EB_104_recientes_sin_imagen_devuelven_null():
    p1, o = escenario_p1()
    fila = Client().get("/api/offers/recent/").json()["results"][0]
    assert fila["product"]["image"] is None
