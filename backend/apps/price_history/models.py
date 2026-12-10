"""Historial de precios: registros inmutables (RF-10, T-HIS-002)."""
from django.core.exceptions import ValidationError
from django.db import models


class PriceRecord(models.Model):
    offer = models.ForeignKey("offers.Offer", on_delete=models.PROTECT, related_name="price_records")
    price = models.DecimalField(max_digits=12, decimal_places=2)
    currency = models.CharField(max_length=3)
    checked_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["checked_at", "id"]
        indexes = [models.Index(fields=["offer", "checked_at"])]

    def save(self, *args, **kwargs):
        if self.pk is not None:
            raise ValidationError("Los registros históricos son inmutables.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError("Los registros históricos no se borran.")
