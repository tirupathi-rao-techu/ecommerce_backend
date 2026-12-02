import uuid
from django.conf import settings
from django.db import models
from orders.models import OrderItem, SubOrder


class ReturnRequest(models.Model):
    RETURN_TYPES = (("REFUND", "Refund"), ("REPLACEMENT", "Replacement"))
    STATUSES = (
        ("REQUESTED", "Requested"),
        ("APPROVED", "Approved"),
        ("PICKUP_ASSIGNED", "Pickup Assigned"),
        ("PICKED_UP", "Picked Up"),
        ("QC_PASSED", "QC Passed"),
        ("QC_FAILED", "QC Failed"),
        ("REFUNDED", "Refunded"),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    sub_order = models.ForeignKey(SubOrder, on_delete=models.CASCADE, related_name="returns")
    order_item = models.ForeignKey(OrderItem, on_delete=models.CASCADE)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reason = models.TextField()
    return_type = models.CharField(max_length=15, choices=RETURN_TYPES, default="REFUND")
    status = models.CharField(max_length=20, choices=STATUSES, default="REQUESTED")
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
