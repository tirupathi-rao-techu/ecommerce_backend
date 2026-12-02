import uuid
from django.conf import settings
from django.db import models
from logistics.models import Hub, Shipment


class DeliveryPartner(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="delivery_profile")
    hub = models.ForeignKey(Hub, on_delete=models.SET_NULL, null=True, blank=True)
    vehicle_type = models.CharField(max_length=30, default="BIKE")
    vehicle_number = models.CharField(max_length=30, blank=True, default="")
    is_available = models.BooleanField(default=True)
    cod_cash_in_hand = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def __str__(self):
        return f"{self.user.full_name} ({self.vehicle_type})"


class DeliveryAssignment(models.Model):
    STATUSES = (
        ("ASSIGNED", "Assigned"),
        ("OUT_FOR_DELIVERY", "Out for Delivery"),
        ("DELIVERED", "Delivered"),
        ("FAILED", "Failed"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    shipment = models.OneToOneField(Shipment, on_delete=models.CASCADE, related_name="assignment")
    partner = models.ForeignKey(DeliveryPartner, on_delete=models.CASCADE, related_name="assignments")
    status = models.CharField(max_length=25, choices=STATUSES, default="ASSIGNED")
    delivery_otp = models.CharField(max_length=6)
    pod_image = models.ImageField(upload_to="pod/", null=True, blank=True)
    cod_collected = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    failure_reason = models.CharField(max_length=255, blank=True, default="")
    delivered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
