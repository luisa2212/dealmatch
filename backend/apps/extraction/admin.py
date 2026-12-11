"""Estado de las recopilaciones y errores (RF-16, RNF-06). Solo lectura; nada se borra."""
from django.contrib import admin

from common.admin_mixins import SinBorrado

from .models import ExtractionRun


@admin.register(ExtractionRun)
class ExtractionRunAdmin(SinBorrado, admin.ModelAdmin):
    list_display = ("store", "status", "started_at", "finished_at", "processed", "created", "updated",
                    "invalid", "errors")
    list_filter = ("status", "store", "source")
    list_select_related = ("store",)
    readonly_fields = ("modulo", "store", "source", "status", "started_at", "finished_at", "processed",
                       "created", "updated", "invalid", "errors", "warnings", "error_detail")
    fields = readonly_fields

    @admin.display(description="Módulo · operación")
    def modulo(self, obj):
        return "extraction · collect"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return request.method == "GET"  # se puede ver el detalle, no editarlo
