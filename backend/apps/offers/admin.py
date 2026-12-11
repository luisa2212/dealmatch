from django.contrib import admin

from common.admin_mixins import SinBorrado

from .models import Offer


@admin.register(Offer)
class OfferAdmin(SinBorrado, admin.ModelAdmin):
    """Ofertas recopiladas: solo consulta (RF-15). Se filtran por tienda, producto y coincidencia."""
    list_display = ("title", "store", "current_price", "currency", "availability", "source",
                    "estado_coincidencia", "producto", "last_checked_at")
    list_filter = ("store", "match__status", "match__product", "source", "availability")
    search_fields = ("title", "store__name", "match__product__name")
    list_select_related = ("store", "match", "match__product")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    @admin.display(description="Coincidencia")
    def estado_coincidencia(self, obj):
        m = getattr(obj, "match", None)
        return m.get_status_display() if m else "Sin coincidencia"

    @admin.display(description="Producto")
    def producto(self, obj):
        m = getattr(obj, "match", None)
        return m.product.name if m else "—"
