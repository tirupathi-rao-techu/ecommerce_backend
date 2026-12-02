from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    AdminBrandViewSet,
    AdminCategoryViewSet,
    AdminProductModerateView,
    AdminProductModerationListView,
    PublicCategoryListView,
    PublicProductDetailView,
    PublicProductListView,
    SellerProductListCreateView,
)

router = DefaultRouter()
router.register("admin/categories", AdminCategoryViewSet, basename="admin-category")
router.register("admin/brands", AdminBrandViewSet, basename="admin-brand")

urlpatterns = [
    path("catalog/categories/", PublicCategoryListView.as_view(), name="public-categories"),
    path("catalog/products/", PublicProductListView.as_view(), name="public-products"),
    path("catalog/products/<slug:slug>/", PublicProductDetailView.as_view(), name="public-product-detail"),
    path("seller/products/", SellerProductListCreateView.as_view(), name="seller-products"),
    path("admin/products/moderation/", AdminProductModerationListView.as_view(), name="admin-product-moderation"),
    path("admin/products/<uuid:pk>/moderate/", AdminProductModerateView.as_view(), name="admin-product-moderate"),
    path("", include(router.urls)),
]
