from django.urls import path
from .views import AdminSellerListView, AdminSellerReviewView, SellerProfileView

urlpatterns = [
    path("sellers/profile/", SellerProfileView.as_view(), name="seller-profile"),
    path("admin/sellers/", AdminSellerListView.as_view(), name="admin-seller-list"),
    path("admin/sellers/<uuid:pk>/review/", AdminSellerReviewView.as_view(), name="admin-seller-review"),
]
