from rest_framework import serializers
from .models import DeliveryAssignment, DeliveryPartner


class DeliveryPartnerSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.full_name", read_only=True)
    phone = serializers.CharField(source="user.phone", read_only=True)

    class Meta:
        model = DeliveryPartner
        fields = ("id", "full_name", "phone", "hub", "vehicle_type", "vehicle_number", "is_available", "cod_cash_in_hand")


class DeliveryAssignmentSerializer(serializers.ModelSerializer):
    tracking_id = serializers.CharField(source="shipment.tracking_id", read_only=True)
    sub_order_number = serializers.CharField(source="shipment.sub_order.sub_order_number", read_only=True)
    shipping_address = serializers.JSONField(source="shipment.sub_order.order.shipping_address", read_only=True)
    payment_method = serializers.CharField(source="shipment.sub_order.order.payment_method", read_only=True)
    amount_to_collect = serializers.DecimalField(source="shipment.sub_order.subtotal", max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = DeliveryAssignment
        fields = (
            "id", "tracking_id", "sub_order_number", "shipping_address",
            "payment_method", "amount_to_collect", "status", "cod_collected",
            "failure_reason", "delivered_at", "created_at",
        )
