from django.urls import include, path
from rest_framework.routers import DefaultRouter
from .views import (
    AdminCouponViewSet,
    ApplyCouponView,
    CartItemAddView,
    CartItemDetailView,
    CartView,
    RemoveCouponView,
    WishlistDeleteView,
    WishlistListCreateView,
)

router = DefaultRouter()
router.register("admin/coupons", AdminCouponViewSet, basename="admin-coupon")

urlpatterns = [
    path("cart/", CartView.as_view(), name="cart-detail"),
    path("cart/items/", CartItemAddView.as_view(), name="cart-item-add"),
    path("cart/items/<uuid:pk>/", CartItemDetailView.as_view(), name="cart-item-detail"),
    path("cart/apply-coupon/", ApplyCouponView.as_view(), name="cart-apply-coupon"),
    path("cart/remove-coupon/", RemoveCouponView.as_view(), name="cart-remove-coupon"),
    path("wishlist/", WishlistListCreateView.as_view(), name="wishlist-list"),
    path("wishlist/<uuid:pk>/", WishlistDeleteView.as_view(), name="wishlist-delete"),
    path("", include(router.urls)),
]
