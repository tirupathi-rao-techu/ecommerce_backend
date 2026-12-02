from rest_framework import serializers
from .models import Cart, CartItem, Coupon, Wishlist


class CouponSerializer(serializers.ModelSerializer):
    class Meta:
        model = Coupon
        fields = ("id", "code", "discount_type", "discount_value", "min_order_amount", "max_discount", "is_active")


class CartItemSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="variant.product.title", read_only=True)
    seller_name = serializers.CharField(source="variant.product.seller.store_name", read_only=True)
    sku = serializers.CharField(source="variant.sku", read_only=True)
    mrp = serializers.DecimalField(source="variant.mrp", max_digits=10, decimal_places=2, read_only=True)
    selling_price = serializers.DecimalField(source="variant.selling_price", max_digits=10, decimal_places=2, read_only=True)

    class Meta:
        model = CartItem
        fields = ("id", "variant", "product_title", "seller_name", "sku", "mrp", "selling_price", "quantity", "saved_for_later")


class WishlistSerializer(serializers.ModelSerializer):
    product_title = serializers.CharField(source="product.title", read_only=True)
    product_slug = serializers.CharField(source="product.slug", read_only=True)

    class Meta:
        model = Wishlist
        fields = ("id", "product", "product_title", "product_slug", "created_at")
