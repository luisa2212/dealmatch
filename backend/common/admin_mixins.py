"""Reglas comunes del panel: nunca borrado físico (UI §7, T-ADM-012), solo desactivar."""
from django.contrib import admin, messages


class SinBorrado:
    def has_delete_permission(self, request, obj=None):
        return False


@admin.action(description="Desactivar seleccionados (no se borran)")
def desactivar(modeladmin, request, queryset):
    n = 0
    for obj in queryset:
        if obj.is_active:
            obj.deactivate()
            n += 1
    modeladmin.message_user(request, f"{n} desactivado(s). Siguen guardados en la base de datos.", messages.SUCCESS)


@admin.action(description="Reactivar seleccionados")
def reactivar(modeladmin, request, queryset):
    n = queryset.filter(is_active=False).update(is_active=True)
    modeladmin.message_user(request, f"{n} reactivado(s).", messages.SUCCESS)
