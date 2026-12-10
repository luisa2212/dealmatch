"""Iteración 1 — Catálogo (docs/tdd/02 §1, T-CAT-001…009)."""
import re
from pathlib import Path

import pytest
from django.db import IntegrityError, transaction

from apps.catalog.models import Brand, Category, Product, ProductImage, ProductSpecification
from apps.catalog.representation import product_detail, product_status

pytestmark = pytest.mark.django_db

CATEGORIAS_INICIALES = {
    "Tecnología y electrónica",
    "Computadoras y accesorios",
    "Electrodomésticos",
    "Hogar y muebles",
    "Belleza y cuidado personal",
}


def test_T_CAT_001_categorias_iniciales_tras_migrar():
    assert set(Category.objects.active().values_list("name", flat=True)) == CATEGORIAS_INICIALES


def test_T_CAT_002_categoria_nueva_desde_datos():
    Category.objects.create(name="Deportes")
    assert "Deportes" in Category.objects.active().values_list("name", flat=True)


def test_T_CAT_003_categorias_no_codificadas_en_el_codigo():
    apps_dir = Path(__file__).resolve().parents[2] / "apps"
    culpables = []
    for py in apps_dir.rglob("*.py"):
        texto = py.read_text(encoding="utf-8")
        for nombre in CATEGORIAS_INICIALES:
            if nombre in texto:
                culpables.append(f"{py.relative_to(apps_dir)}: {nombre}")
    assert culpables == []


def test_T_CAT_004_desactivar_categoria_no_borra_y_conserva_productos():
    cat = Category.objects.create(name="Temporal")
    p = Product.objects.create(name="Algo", category=cat)
    cat.deactivate()
    cat.refresh_from_db()
    p.refresh_from_db()
    assert Category.objects.filter(pk=cat.pk).exists()
    assert cat not in Category.objects.active()
    assert p.category_id == cat.pk


@pytest.mark.parametrize("duplicado", ["Hogar y muebles", "HOGAR Y MUEBLES", "Electrodomesticos"])
def test_T_CAT_005_nombre_duplicado_sin_distinguir_mayusculas_ni_tildes(duplicado):
    with pytest.raises(IntegrityError), transaction.atomic():
        Category.objects.create(name=duplicado)


def test_T_CAT_006_producto_canonico_completo():
    cat = Category.objects.first()
    marca = Brand.objects.create(name="Marca Z")
    p = Product.objects.create(name="Teléfono X", brand=marca, model="X1", description="Desc", category=cat)
    ProductImage.objects.create(product=p, url="https://img.example/1.jpg")
    ProductImage.objects.create(product=p, url="https://img.example/2.jpg")
    ProductSpecification.objects.create(product=p, key="Pantalla", value="6.1 in")
    d = product_detail(p)
    assert d["name"] == "Teléfono X" and d["brand"] == "Marca Z" and d["model"] == "X1"
    assert len(d["images"]) == 2 and d["specifications"] == [{"key": "Pantalla", "value": "6.1 in"}]


def test_T_CAT_007_producto_sin_datos_opcionales_no_rompe():
    p = Product.objects.create(name="P5", category=Category.objects.first())
    d = product_detail(p)
    assert d["description"] is None and d["description_available"] is False
    assert d["images"] == [] and d["images_available"] is False
    assert d["specifications"] == [] and d["specifications_available"] is False
    assert d["brand"] is None


def test_T_CAT_008_producto_desactivado_informa_inactivo():
    p = Product.objects.create(name="P4", category=Category.objects.first(), is_active=False)
    assert product_status(p.pk) == "inactivo"
    assert product_status(999999) == "no_encontrado"
    p.is_active = True
    p.save()
    assert product_status(p.pk) == "activo"


def test_T_CAT_009_atributos_de_variante_estructurados():
    p = Product.objects.create(
        name="Teléfono X", category=Category.objects.first(),
        variant_attributes={"Capacidad": "128 gb", "color": "Negro"},
    )
    p.refresh_from_db()
    assert p.variant_attributes == {"capacidad": "128gb", "color": "negro"}
