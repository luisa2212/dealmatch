"""Catálogo: categorías, marcas y productos canónicos (RF-02, RF-06, RF-14, REQ §4).
Las categorías son DATOS (T-CAT-003): las iniciales viven en data/initial_categories.json."""
from django.db import models

from common.text import fold, normalize_attributes


class ActiveQuerySet(models.QuerySet):
    def active(self):
        return self.filter(is_active=True)


class Category(models.Model):
    name = models.CharField(max_length=120)
    normalized_name = models.CharField(max_length=120, unique=True, editable=False)
    is_active = models.BooleanField(default=True)
    # Atributos de variante relevantes para la coincidencia (T-MAT-004), p. ej. ["capacidad", "color"].
    relevant_variant_attributes = models.JSONField(default=list, blank=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["name"]

    def save(self, *args, **kwargs):
        self.normalized_name = fold(self.name)
        self.relevant_variant_attributes = [fold(a) for a in self.relevant_variant_attributes]
        super().save(*args, **kwargs)

    def deactivate(self):
        """Baja lógica: nunca se borra físicamente (T-CAT-004)."""
        self.is_active = False
        self.save(update_fields=["is_active"])

    def __str__(self):
        return self.name


class Brand(models.Model):
    name = models.CharField(max_length=120)
    normalized_name = models.CharField(max_length=120, unique=True, editable=False)

    def save(self, *args, **kwargs):
        self.normalized_name = fold(self.name)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class Product(models.Model):
    """Producto canónico: la entidad única a la que se asocian ofertas de varias tiendas."""
    name = models.CharField(max_length=255)
    search_text = models.TextField(editable=False, default="")
    brand = models.ForeignKey(Brand, null=True, blank=True, on_delete=models.PROTECT, related_name="products")
    model = models.CharField(max_length=120, blank=True, default="")
    description = models.TextField(blank=True, default="")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    variant_attributes = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = ActiveQuerySet.as_manager()

    class Meta:
        ordering = ["name", "id"]

    def save(self, *args, **kwargs):
        self.variant_attributes = normalize_attributes(self.variant_attributes)
        partes = [self.name, self.model, self.brand.name if self.brand_id else ""]
        partes += list(self.variant_attributes.values())
        self.search_text = fold(" ".join(p for p in partes if p))
        super().save(*args, **kwargs)

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="images")
    url = models.URLField(max_length=1000)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]


class ProductSpecification(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="specifications")
    key = models.CharField(max_length=120)
    value = models.CharField(max_length=500)
    position = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["position", "id"]
