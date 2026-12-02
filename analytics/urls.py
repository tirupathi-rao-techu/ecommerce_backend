from django.urls import path
from .views import AdminAnalyticsView, LogisticsAnalyticsView, SellerAnalyticsView

urlpatterns = [
    path("analytics/admin/", AdminAnalyticsView.as_view(), name="analytics-admin"),
    path("analytics/seller/", SellerAnalyticsView.as_view(), name="analytics-seller"),
    path("analytics/logistics/", LogisticsAnalyticsView.as_view(), name="analytics-logistics"),
]
