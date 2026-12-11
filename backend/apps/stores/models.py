"""Tiendas y su configuración de fuente (RF-13, RNF-08, RNF-10, ARQ §4)."""
from django.core.validators import RegexValidator, URLValidator
from django.db import models

http_url = URLValidator(schemes=["http", "https"])
env_var_name = RegexValidator(r"^[A-Z_][A-Z0-9_]*$", "Debe ser el NOMBRE de una variable de entorno, no un secreto.")


class Store(models.Model):
    class Extractor(models.TextChoices):
        HTML = "html", "HTML estático"
        BROWSER = "browser", "Navegador (JavaScript)"
        API = "api", "API oficial"

    name = models.CharField(max_length=120, unique=True)
    base_url = models.CharField(max_length=500, validators=[http_url])
    logo_url = models.CharField(max_length=1000, blank=True, default="", validators=[http_url])
    is_active = models.BooleanField(default=True)
    # Configuración de fuente
    extractor_type = models.CharField(max_length=20, choices=Extractor.choices, default=Extractor.HTML)
    requires_javascript = models.BooleanField(default=False)
    extraction_allowed = models.BooleanField(default=True, help_text="Falso si los términos del sitio no lo permiten (RNF-10).")
    request_delay_seconds = models.PositiveIntegerField(default=2)
    max_requests_per_run = models.PositiveIntegerField(default=100)
    # RNF-08: solo se guarda el NOMBRE de la variable de entorno con el secreto, nunca el valor.
    credentials_env_var = models.CharField(max_length=100, blank=True, default="", validators=[env_var_name])

    class Meta:
        ordering = ["name"]
        verbose_name = "tienda"
        verbose_name_plural = "Tiendas"

    def can_be_collected(self) -> bool:
        return self.is_active and self.extraction_allowed

    def deactivate(self):
        self.is_active = False
        self.save(update_fields=["is_active"])

    def __str__(self):
        return self.name
