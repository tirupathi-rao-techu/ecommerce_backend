from rest_framework import serializers
from .models import Order, OrderItem, SubOrder


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ("id", "product_title", "sku", "quantity", "unit_price", "total_price")


class SubOrderSerializer(serializers.ModelSerializer):
    seller_name = serializers.CharField(source="seller.store_name", read_only=True)
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = SubOrder
        fields = ("id", "sub_order_number", "seller_name", "subtotal", "status", "tracking_number", "items", "created_at")


class OrderSerializer(serializers.ModelSerializer):
    sub_orders = SubOrderSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ("id", "order_number", "shipping_address", "total_amount", "payment_method", "payment_status", "sub_orders", "created_at")
