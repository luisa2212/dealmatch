"""Coincidencia entre una oferta y un producto canónico (RN-3, RN-4, RNF-07, RF-15)."""
from django.conf import settings
from django.db import models


class ProductMatch(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Pendiente de revisión"
        APPROVED = "approved", "Aprobada"
        REJECTED = "rejected", "Rechazada"

    offer = models.OneToOneField("offers.Offer", on_delete=models.PROTECT, related_name="match")
    product = models.ForeignKey("catalog.Product", on_delete=models.PROTECT, related_name="matches")
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.PENDING)
    # Una decisión humana no la revierte la automatización (T-MAT-011).
    decided_manually = models.BooleanField(default=False)
    reason = models.CharField(max_length=255, blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)


class MatchAuditLog(models.Model):
    """Quién y cuándo cambió una coincidencia (T-MAT-009)."""
    match = models.ForeignKey(ProductMatch, on_delete=models.PROTECT, related_name="audit")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=20)
    from_status = models.CharField(max_length=10, blank=True, default="")
    to_status = models.CharField(max_length=10, blank=True, default="")
    from_product_id = models.BigIntegerField(null=True)
    to_product_id = models.BigIntegerField(null=True)
    at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["at", "id"]
