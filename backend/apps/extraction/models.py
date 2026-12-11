"""Registro de cada ejecución de extracción por tienda (T-OBS-002, T-OBS-004)."""
from django.db import models


class ExtractionRun(models.Model):
    class Status(models.TextChoices):
        RUNNING = "running", "En curso"
        OK = "ok", "Correcta"
        FAILED = "failed", "Fallida"
        STOPPED = "stopped", "Detenida por el sitio o por el límite"
        SKIPPED_POLICY = "skipped_policy", "Omitida: la tienda no permite la extracción"
        SKIPPED_INACTIVE = "skipped_inactive", "Omitida: tienda inactiva"

    store = models.ForeignKey("stores.Store", on_delete=models.PROTECT, related_name="extraction_runs")
    source = models.CharField(max_length=40, blank=True, default="")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.RUNNING)
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True)
    processed = models.PositiveIntegerField(default=0)
    created = models.PositiveIntegerField(default=0)
    updated = models.PositiveIntegerField(default=0)
    invalid = models.PositiveIntegerField(default=0)
    errors = models.PositiveIntegerField(default=0)
    warnings = models.JSONField(default=list, blank=True)
    error_detail = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["-started_at", "-id"]
