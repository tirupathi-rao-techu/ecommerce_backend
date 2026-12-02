import uuid
from django.db import models
from orders.models import SubOrder


class Hub(models.Model):
    HUB_TYPES = (("ORIGIN", "Origin"), ("SORTING", "Sorting"), ("DELIVERY", "Delivery"))

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=120)
    code = models.CharField(max_length=30, unique=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    hub_type = models.CharField(max_length=15, choices=HUB_TYPES, default="SORTING")

    def __str__(self):
        return f"{self.code} ({self.city})"


class Shipment(models.Model):
    STATUSES = (
        ("PICKUP_PENDING", "Pickup Pending"),
        ("PICKED_UP", "Picked Up"),
        ("IN_TRANSIT", "In Transit"),
        ("AT_DESTINATION_HUB", "At Destination Hub"),
        ("OUT_FOR_DELIVERY", "Out for Delivery"),
        ("DELIVERED", "Delivered"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sub_order = models.OneToOneField(SubOrder, on_delete=models.CASCADE, related_name="shipment")
    tracking_id = models.CharField(max_length=40, unique=True)
    origin_hub = models.ForeignKey(Hub, on_delete=models.SET_NULL, null=True, related_name="origin_shipments")
    destination_hub = models.ForeignKey(Hub, on_delete=models.SET_NULL, null=True, related_name="dest_shipments")
    current_hub = models.ForeignKey(Hub, on_delete=models.SET_NULL, null=True, blank=True, related_name="current_shipments")
    status = models.CharField(max_length=25, choices=STATUSES, default="PICKUP_PENDING")
    created_at = models.DateTimeField(auto_now_add=True)


class Manifest(models.Model):
    STATUSES = (("OPEN", "Open"), ("DISPATCHED", "Dispatched"), ("RECEIVED", "Received"))

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    manifest_code = models.CharField(max_length=40, unique=True)
    source_hub = models.ForeignKey(Hub, on_delete=models.PROTECT, related_name="outbound_manifests")
    destination_hub = models.ForeignKey(Hub, on_delete=models.PROTECT, related_name="inbound_manifests")
    shipments = models.ManyToManyField(Shipment, related_name="manifests")
    vehicle_number = models.CharField(max_length=30)
    status = models.CharField(max_length=20, choices=STATUSES, default="DISPATCHED")
    dispatched_at = models.DateTimeField(auto_now_add=True)
    received_at = models.DateTimeField(null=True, blank=True)


class TrackingEvent(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    shipment = models.ForeignKey(Shipment, on_delete=models.CASCADE, related_name="events")
    hub = models.ForeignKey(Hub, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=30)
    description = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)
