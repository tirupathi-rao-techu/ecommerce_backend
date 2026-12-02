from django.urls import path
from .views import ProductReviewListView, ReviewCreateView

urlpatterns = [
    path("reviews/", ReviewCreateView.as_view(), name="review-create"),
    path("catalog/products/<slug:slug>/reviews/", ProductReviewListView.as_view(), name="product-reviews"),
]
