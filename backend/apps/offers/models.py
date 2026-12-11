"""Ofertas: el listado de una tienda con su precio actual (RN-2, RN-7, RN-8, RNF-09, RF-18)."""
from django.db import models
from django.db.models import Q


class OfferQuerySet(models.QuerySet):
    def current(self):
        """Vigente: tienda activa y listado no retirado (RF-08, T-OFF-015)."""
        return self.filter(store__is_active=True, listing_removed=False, last_checked_at__isnull=False)


class Offer(models.Model):
    class Availability(models.TextChoices):
        UNKNOWN = "unknown", "No confirmado"
        IN_STOCK = "in_stock", "Disponible"
        OUT_OF_STOCK = "out_of_stock", "Agotado (según la tienda)"

    store = models.ForeignKey("stores.Store", on_delete=models.PROTECT, related_name="offers")
    listing_url = models.CharField(max_length=1000)
    listing_key = models.CharField(max_length=1000, editable=False)
    title = models.CharField(max_length=500)
    listing_attributes = models.JSONField(default=dict, blank=True)
    current_price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3, default="USD")
    shipping_cost = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    availability = models.CharField(max_length=20, choices=Availability.choices, default=Availability.UNKNOWN)
    last_checked_at = models.DateTimeField(null=True)
    listing_removed = models.BooleanField(default=False)
    # Origen de la captura (D-01): scraping de la página de la tienda o dataset público.
    source = models.CharField(max_length=20, choices=[("scraping", "Scraping"), ("dataset", "Dataset público")],
                              default="scraping")
    created_at = models.DateTimeField(auto_now_add=True)

    objects = OfferQuerySet.as_manager()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["store", "listing_key"], name="offer_unica_por_tienda_y_listado"),
            models.CheckConstraint(condition=Q(current_price__gt=0), name="offer_precio_positivo"),
        ]

    def is_current(self) -> bool:
        return self.store.is_active and not self.listing_removed and self.last_checked_at is not None

    def __str__(self):
        return f"{self.store} · {self.title}"
