import uuid
from django.db import models
from orders.models import Order


class Payment(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="payment")
    gateway = models.CharField(max_length=30, default="COD")
    gateway_order_id = models.CharField(max_length=100, blank=True, default="")
    gateway_payment_id = models.CharField(max_length=100, blank=True, default="")
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    status = models.CharField(max_length=20, default="PENDING")
    created_at = models.DateTimeField(auto_now_add=True)


class SellerLedger(models.Model):
    PAYOUT_STATUSES = (("PENDING", "Pending"), ("SETTLED", "Settled"))

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    seller = models.ForeignKey("sellers.SellerProfile", on_delete=models.CASCADE, related_name="ledger_entries")
    sub_order = models.OneToOneField("orders.SubOrder", on_delete=models.CASCADE, related_name="ledger")
    gross_amount = models.DecimalField(max_digits=12, decimal_places=2)
    commission_fee = models.DecimalField(max_digits=12, decimal_places=2)
    net_payable = models.DecimalField(max_digits=12, decimal_places=2)
    payout_status = models.CharField(max_length=15, choices=PAYOUT_STATUSES, default="PENDING")
    settled_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
