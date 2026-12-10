"""Datos de prueba canónicos (docs/tdd/00 §5). Ficticios."""
from datetime import timedelta
from decimal import Decimal

from django.utils import timezone

from apps.catalog.models import Category, Product
from apps.stores.models import Store


def tienda(nombre, **kw):
    datos = {"base_url": f"https://{nombre.lower().replace(' ', '')}.example"}
    datos.update(kw)
    return Store.objects.create(name=nombre, **datos)


def categoria(nombre="Tecnología y electrónica"):
    return Category.objects.get(name=nombre)


def producto(nombre="Teléfono X", cat=None, **kw):
    return Product.objects.create(name=nombre, category=cat or categoria(), **kw)


def hace(**kw):
    return timezone.now() - timedelta(**kw)


def D(x):
    return Decimal(str(x))
