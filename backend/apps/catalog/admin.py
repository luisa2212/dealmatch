from django.contrib import admin

from common.admin_mixins import SinBorrado, desactivar, reactivar

from .models import Brand, Category, Product, ProductImage, ProductSpecification


@admin.register(Category)
class CategoryAdmin(SinBorrado, admin.ModelAdmin):
    list_display = ("name", "is_active")
    list_filter = ("is_active",)
    search_fields = ("name",)
    actions = [desactivar, reactivar]
    fields = ("name", "is_active", "relevant_variant_attributes")


@admin.register(Brand)
class BrandAdmin(SinBorrado, admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)


class ImagenInline(admin.TabularInline):
    model = ProductImage
    extra = 0


class EspecificacionInline(admin.TabularInline):
    model = ProductSpecification
    extra = 0


@admin.register(Product)
class ProductAdmin(SinBorrado, admin.ModelAdmin):
    list_display = ("name", "brand", "category", "is_active", "updated_at")
    list_filter = ("is_active", "category")
    search_fields = ("name", "model", "brand__name")
    actions = [desactivar, reactivar]
    fields = ("name", "brand", "model", "category", "description", "variant_attributes", "is_active")
    inlines = [ImagenInline, EspecificacionInline]
