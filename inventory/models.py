import uuid
from django.db import models
from catalog.models import ProductVariant


class Inventory(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    variant = models.OneToOneField(ProductVariant, on_delete=models.CASCADE, related_name="inventory")
    stock_qty = models.PositiveIntegerField(default=0)
    reserved_qty = models.PositiveIntegerField(default=0)
    low_stock_threshold = models.PositiveIntegerField(default=5)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def available_qty(self):
        return max(0, self.stock_qty - self.reserved_qty)

    def __str__(self):
        return f"{self.variant.sku}: {self.available_qty}"
