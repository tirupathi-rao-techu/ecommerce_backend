from django.urls import path
from .views import AdminSettlePayoutView, SellerPayoutListView

urlpatterns = [
    path("seller/payouts/", SellerPayoutListView.as_view(), name="seller-payouts"),
    path("admin/payouts/<uuid:pk>/settle/", AdminSettlePayoutView.as_view(), name="admin-settle-payout"),
]
