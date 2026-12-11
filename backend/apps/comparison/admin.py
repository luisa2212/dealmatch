"""Revisión de coincidencias (RF-15, FLUJO-6): aprobar, rechazar o reasignar, siempre auditado."""
from django import forms
from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404, redirect
from django.template.response import TemplateResponse
from django.urls import path

from apps.catalog.models import Product
from common.admin_mixins import SinBorrado

from . import review
from .matching import evaluate
from .models import MatchAuditLog, ProductMatch


def _aplicar(modeladmin, request, queryset, funcion, verbo):
    ok = 0
    for m in queryset.select_related("offer", "product"):
        try:
            funcion(m, request.user)
            ok += 1
        except ValidationError as exc:
            modeladmin.message_user(request, f"{m.offer}: {exc.messages[0]}", messages.WARNING)
    if ok:
        modeladmin.message_user(request, f"{ok} coincidencia(s) {verbo}.", messages.SUCCESS)


@admin.action(description="Aprobar coincidencias seleccionadas")
def aprobar(modeladmin, request, queryset):
    _aplicar(modeladmin, request, queryset, review.approve, "aprobada(s)")


@admin.action(description="Rechazar (mantener separados)")
def rechazar(modeladmin, request, queryset):
    _aplicar(modeladmin, request, queryset, review.reject, "rechazada(s)")


class AuditoriaInline(admin.TabularInline):
    model = MatchAuditLog
    extra = 0
    can_delete = False
    fields = ("at", "actor", "action", "from_status", "to_status", "from_product_id", "to_product_id")
    readonly_fields = fields

    def has_add_permission(self, request, obj=None):
        return False


class ReasignarForm(forms.Form):
    product = forms.ModelChoiceField(queryset=Product.objects.filter(is_active=True), label="Producto correcto")


@admin.register(ProductMatch)
class ProductMatchAdmin(SinBorrado, admin.ModelAdmin):
    list_display = ("listado", "tienda", "product", "status", "decided_manually", "updated_at")
    list_filter = ("status", "decided_manually")
    search_fields = ("offer__title", "product__name")
    list_select_related = ("offer", "offer__store", "product")
    actions = [aprobar, rechazar]
    readonly_fields = ("offer", "product", "status", "decided_manually", "reason", "updated_at",
                       "caracteristicas_sin_confirmar")
    inlines = [AuditoriaInline]
    change_form_template = "admin_dealmatch/productmatch_change.html"

    def has_add_permission(self, request):
        return False

    @admin.display(description="Listado de la tienda")
    def listado(self, obj):
        return obj.offer.title

    @admin.display(description="Tienda")
    def tienda(self, obj):
        return obj.offer.store.name

    @admin.display(description="Características que no pudieron confirmarse")
    def caracteristicas_sin_confirmar(self, obj):
        res = evaluate(obj.offer.title, obj.offer.listing_attributes, obj.product)
        return "; ".join(res.reasons) or "—"

    def get_urls(self):
        return [path("<int:pk>/reasignar/", self.admin_site.admin_view(self.reasignar),
                     name="comparison_productmatch_reasignar")] + super().get_urls()

    def reasignar(self, request, pk):
        m = get_object_or_404(ProductMatch, pk=pk)
        form = ReasignarForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            try:
                review.reassign(m, form.cleaned_data["product"], request.user)
                self.message_user(request, "Coincidencia reasignada.", messages.SUCCESS)
            except ValidationError as exc:
                self.message_user(request, exc.messages[0], messages.WARNING)
            return redirect("admin:comparison_productmatch_change", m.pk)
        return TemplateResponse(request, "admin_dealmatch/reasignar.html", {
            **self.admin_site.each_context(request), "form": form, "match": m, "opts": self.model._meta,
            "title": "Reasignar coincidencia"})
