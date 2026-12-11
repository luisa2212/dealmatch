from django.contrib import admin

from common.admin_mixins import SinBorrado, desactivar, reactivar

from .models import Store


@admin.register(Store)
class StoreAdmin(SinBorrado, admin.ModelAdmin):
    list_display = ("name", "base_url", "is_active", "extractor_type", "extraction_allowed")
    list_filter = ("is_active", "extraction_allowed", "extractor_type")
    search_fields = ("name", "base_url")
    actions = [desactivar, reactivar]
    fieldsets = (
        (None, {"fields": ("name", "base_url", "logo_url", "is_active")}),
        ("Configuración de la fuente", {"fields": (
            "extractor_type", "requires_javascript", "extraction_allowed",
            "request_delay_seconds", "max_requests_per_run", "credentials_env_var"),
            "description": "Las credenciales nunca se guardan aquí: solo el NOMBRE de la variable de "
                           "entorno que las contiene (RNF-08)."}),
    )
