"""Representación de productos tolerante a datos ausentes (T-CAT-007, T-CAT-008)."""
from .models import Product


def product_detail(product: Product) -> dict:
    images = [i.url for i in product.images.all()]
    specs = [{"key": s.key, "value": s.value} for s in product.specifications.all()]
    return {
        "id": product.pk,
        "name": product.name,
        "brand": product.brand.name if product.brand_id else None,
        "model": product.model or None,
        "category": {"id": product.category_id, "name": product.category.name},
        "description": product.description or None,
        "description_available": bool(product.description),
        "images": images,
        "images_available": bool(images),
        "specifications": specs,
        "specifications_available": bool(specs),
        "variant_attributes": product.variant_attributes,
        "status": "activo" if product.is_active else "inactivo",
    }


def product_status(product_id) -> str:
    """'activo' | 'inactivo' | 'no_encontrado' — nunca error 500."""
    activo = Product.objects.filter(pk=product_id).values_list("is_active", flat=True).first()
    if activo is None:
        return "no_encontrado"
    return "activo" if activo else "inactivo"
