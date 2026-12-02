from django.urls import path
from .views import SellerInventoryUpdateView

urlpatterns = [
    path("seller/inventory/<uuid:variant_id>/", SellerInventoryUpdateView.as_view(), name="seller-inventory-update"),
]
