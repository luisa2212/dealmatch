"""Rutas de la API pública (PROPUESTAS en docs/tdd/03; solo lectura)."""
from django.urls import path, re_path

from apps.catalog.api import CategoryListView, CategoryProductsView, ProductDetailView, ProductSearchView
from apps.offers.api import RecentOffersView
from apps.price_history.api import ProductHistoryView
from common.views import api_not_found, health

urlpatterns = [
    path("health/", health, name="health"),
    path("categories/", CategoryListView.as_view(), name="categories"),
    path("categories/<int:category_id>/products/", CategoryProductsView.as_view(), name="category-products"),
    path("products/", ProductSearchView.as_view(), name="product-search"),
    path("products/<int:product_id>/", ProductDetailView.as_view(), name="product-detail"),
    path("products/<int:product_id>/history/", ProductHistoryView.as_view(), name="product-history"),
    path("offers/recent/", RecentOffersView.as_view(), name="recent-offers"),
    re_path(r"^.*$", api_not_found),
]
