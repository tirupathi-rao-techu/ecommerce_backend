from django.urls import path
from .views import (
    HubListCreateView,
    ManifestListCreateView,
    ManifestReceiveView,
    PickupQueueView,
    ShipmentInscanView,
    ShipmentListView,
    TrackShipmentView,
)

urlpatterns = [
    path("logistics/hubs/", HubListCreateView.as_view(), name="logistics-hubs"),
    path("logistics/pickups/", PickupQueueView.as_view(), name="logistics-pickups"),
    path("logistics/shipments/", ShipmentListView.as_view(), name="logistics-shipments"),
    path("logistics/shipments/<uuid:sub_order_id>/inscan/", ShipmentInscanView.as_view(), name="logistics-inscan"),
    path("logistics/manifests/", ManifestListCreateView.as_view(), name="logistics-manifests"),
    path("logistics/manifests/<uuid:pk>/receive/", ManifestReceiveView.as_view(), name="logistics-manifest-receive"),
    path("logistics/track/<str:tracking_id>/", TrackShipmentView.as_view(), name="logistics-track"),
]
