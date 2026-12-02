from django.urls import path
from .views import (
    AdminOrderListView,
    CheckoutView,
    CustomerOrderListView,
    CustomerSubOrderCancelView,
    SellerOrderActionView,
    SellerOrderListView,
)

urlpatterns = [
    path("orders/checkout/", CheckoutView.as_view(), name="order-checkout"),
    path("orders/", CustomerOrderListView.as_view(), name="customer-orders"),
    path("orders/<uuid:pk>/cancel/", CustomerSubOrderCancelView.as_view(), name="customer-order-cancel"),
    path("seller/orders/", SellerOrderListView.as_view(), name="seller-orders"),
    path("seller/orders/<uuid:pk>/<str:action>/", SellerOrderActionView.as_view(), name="seller-order-action"),
    path("admin/orders/", AdminOrderListView.as_view(), name="admin-orders"),
]
