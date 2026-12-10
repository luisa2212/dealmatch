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


def oferta(store, precio, url=None, checked=None, **kw):
    from apps.offers.services import record_observation
    return record_observation(store=store, listing_url=url or f"{store.base_url}/p/{precio}",
                              title=kw.pop("title", "Teléfono X 128 GB Negro"), price=str(precio),
                              currency=kw.pop("currency", "USD"), checked_at=checked or hace(hours=2), **kw)


def asociar(off, prod, status="approved"):
    from apps.comparison.models import ProductMatch
    return ProductMatch.objects.create(offer=off, product=prod, status=status)


def escenario_p1():
    """P1 con A=799 (aprobada), B=779 (aprobada), C=749 (pendiente), D=700 (tienda inactiva)."""
    p1 = producto("Teléfono X 128 GB Negro", variant_attributes={"capacidad": "128 GB", "color": "Negro"})
    A, B, C, Dt = (tienda(f"Tienda {x}") for x in "ABCD")
    a = asociar(oferta(A, "799.00", availability="in_stock"), p1).offer
    b = asociar(oferta(B, "779.00", checked=hace(days=1)), p1).offer
    c = asociar(oferta(C, "749.00"), p1, "pending").offer
    d = asociar(oferta(Dt, "700.00"), p1).offer
    Dt.deactivate()
    return p1, {"A": a, "B": b, "C": c, "D": d}
