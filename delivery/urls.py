from django.urls import path
from .views import (
    AssignRiderView,
    CompleteDeliveryView,
    LogisticsRiderListView,
    RiderAssignmentListView,
    RiderAvailabilityView,
    StartDeliveryView,
)

urlpatterns = [
    path("logistics/riders/", LogisticsRiderListView.as_view(), name="logistics-riders"),
    path("logistics/assign-rider/", AssignRiderView.as_view(), name="logistics-assign-rider"),
    path("delivery/availability/", RiderAvailabilityView.as_view(), name="delivery-availability"),
    path("delivery/assignments/", RiderAssignmentListView.as_view(), name="delivery-assignments"),
    path("delivery/assignments/<uuid:pk>/start/", StartDeliveryView.as_view(), name="delivery-start"),
    path("delivery/assignments/<uuid:pk>/complete/", CompleteDeliveryView.as_view(), name="delivery-complete"),
]
