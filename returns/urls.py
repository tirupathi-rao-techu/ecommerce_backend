from django.urls import path
from .views import ReturnListCreateView, ReturnQCView

urlpatterns = [
    path("returns/", ReturnListCreateView.as_view(), name="returns-list-create"),
    path("logistics/returns/<uuid:pk>/qc/", ReturnQCView.as_view(), name="logistics-return-qc"),
]
