"""Búsqueda y exploración: solo base de datos, nunca red externa (RF-01, RF-02, RNF-05)."""
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.paginator import EmptyPage, Paginator
from django.db.models import F, Min, Q

from apps.comparison.service import card_summary
from common.text import fold

from .models import Category, Product

ORDENES = {
    "name": [F("name").asc(), F("id").asc()],
    "-name": [F("name").desc(), F("id").asc()],
    "price": [F("min_price").asc(nulls_last=True), F("id").asc()],
    "-price": [F("min_price").desc(nulls_last=True), F("id").asc()],
}


class CategoryUnavailable(Exception):
    """La categoría no existe o está desactivada (T-SRC-008)."""


def _base():
    vigente = Q(matches__status="approved", matches__offer__store__is_active=True,
                matches__offer__listing_removed=False,
                matches__offer__currency=settings.BASE_CURRENCY)
    return (Product.objects.active().filter(category__is_active=True)
            .select_related("brand", "category")
            .annotate(min_price=Min("matches__offer__current_price", filter=vigente)))


def _pagina(qs, page, page_size, ordering):
    if ordering not in ORDENES:
        raise ValidationError(f"Orden no soportado: {ordering!r}")
    size = max(1, min(int(page_size or settings.SEARCH_PAGE_SIZE), settings.SEARCH_MAX_PAGE_SIZE))
    pag = Paginator(qs.order_by(*ORDENES[ordering]), size)
    try:
        pagina = pag.page(page or 1)
    except EmptyPage as exc:
        raise ValidationError("Página fuera de rango.") from exc
    return {
        "count": pag.count, "page": pagina.number, "page_size": size, "num_pages": pag.num_pages,
        "state": "ok" if pag.count else "sin_resultados",
        "results": [_fila(p) for p in pagina.object_list],
    }


def _fila(p):
    imagen = p.images.first()
    return {"id": p.pk, "name": p.name, "brand": p.brand.name if p.brand_id else None,
            "model": p.model or None,
            "category": {"id": p.category_id, "name": p.category.name},
            "image": imagen.url if imagen else None, **card_summary(p)}


def search_products(q, page=1, page_size=None, ordering="name", category=None):
    terminos = fold(q).split()
    if not terminos:
        raise ValidationError("Escribe qué producto buscas.")
    qs = _base()
    for t in terminos:  # __contains escapa % y _: se tratan como texto literal (T-SRC-012)
        qs = qs.filter(search_text__contains=t)
    if category is not None:
        qs = qs.filter(category_id=category)
    return _pagina(qs, page, page_size, ordering)


def explore_category(category_id, page=1, page_size=None, ordering="name"):
    if not Category.objects.active().filter(pk=category_id).exists():
        raise CategoryUnavailable(category_id)
    return _pagina(_base().filter(category_id=category_id), page, page_size, ordering)
