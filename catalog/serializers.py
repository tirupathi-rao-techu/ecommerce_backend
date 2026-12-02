from django.utils.text import slugify
from rest_framework import serializers
from inventory.models import Inventory
from .models import Brand, Category, Product, ProductImage, ProductVariant


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ("id", "name", "slug", "parent", "image", "is_active")
        read_only_fields = ("id", "slug")

    def create(self, validated_data):
        validated_data["slug"] = slugify(validated_data["name"])
        return super().create(validated_data)


class BrandSerializer(serializers.ModelSerializer):
    class Meta:
        model = Brand
        fields = ("id", "name", "slug", "logo")
        read_only_fields = ("id", "slug")

    def create(self, validated_data):
        validated_data["slug"] = slugify(validated_data["name"])
        return super().create(validated_data)


class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ("id", "image", "is_primary", "sort_order")


class ProductVariantSerializer(serializers.ModelSerializer):
    available_qty = serializers.IntegerField(source="inventory.available_qty", read_only=True, default=0)

    class Meta:
        model = ProductVariant
        fields = ("id", "sku", "attributes", "mrp", "selling_price", "is_active", "available_qty")


class ProductSerializer(serializers.ModelSerializer):
    category_name = serializers.CharField(source="category.name", read_only=True)
    brand_name = serializers.CharField(source="brand.name", read_only=True, default="")
    seller_name = serializers.CharField(source="seller.store_name", read_only=True)
    variants = ProductVariantSerializer(many=True, read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = (
            "id", "seller", "seller_name", "category", "category_name",
            "brand", "brand_name", "title", "slug", "description",
            "highlights", "status", "rejection_reason", "variants", "images", "created_at",
        )
        read_only_fields = ("id", "seller", "slug", "status", "rejection_reason", "created_at")


class SellerProductCreateSerializer(serializers.ModelSerializer):
    sku = serializers.CharField(write_only=True)
    mrp = serializers.DecimalField(max_digits=10, decimal_places=2, write_only=True)
    selling_price = serializers.DecimalField(max_digits=10, decimal_places=2, write_only=True)
    stock_qty = serializers.IntegerField(write_only=True, min_value=0, default=10)
    attributes = serializers.JSONField(write_only=True, required=False, default=dict)

    class Meta:
        model = Product
        fields = ("id", "category", "brand", "title", "description", "highlights", "sku", "mrp", "selling_price", "stock_qty", "attributes")

    def create(self, validated_data):
        sku = validated_data.pop("sku")
        mrp = validated_data.pop("mrp")
        selling_price = validated_data.pop("selling_price")
        stock_qty = validated_data.pop("stock_qty")
        attributes = validated_data.pop("attributes", {})
        base_slug = slugify(validated_data["title"])
        slug = base_slug
        counter = 1
        while Product.objects.filter(slug=slug).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        product = Product.objects.create(slug=slug, **validated_data)
        variant = ProductVariant.objects.create(
            product=product, sku=sku, mrp=mrp, selling_price=selling_price, attributes=attributes
        )
        Inventory.objects.create(variant=variant, stock_qty=stock_qty)
        return product
