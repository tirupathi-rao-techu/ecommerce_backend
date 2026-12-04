from decimal import Decimal
from django.contrib.auth import get_user_model
from rest_framework import status
from rest_framework.test import APITestCase
from cart.models import Cart, CartItem, Coupon
from catalog.models import Brand, Category, Product, ProductVariant
from inventory.models import Inventory
from sellers.models import SellerProfile

User = get_user_model()


class MarketplaceWorkflowTests(APITestCase):
    def setUp(self):
        self.customer = User.objects.create_user(
            email="buyer@example.com", password="Password123!", full_name="Buyer", role="CUSTOMER"
        )
        self.other_user = User.objects.create_user(
            email="other@example.com", password="Password123!", full_name="Other", role="CUSTOMER"
        )
        self.seller_user = User.objects.create_user(
            email="seller@example.com", password="Password123!", full_name="Seller", role="SELLER"
        )
        self.seller = SellerProfile.objects.create(
            user=self.seller_user, store_name="Test Store", verification_status="APPROVED"
        )
        self.category = Category.objects.create(name="Electronics", slug="electronics")
        self.brand = Brand.objects.create(name="TestBrand", slug="testbrand")
        self.product = Product.objects.create(
            seller=self.seller, category=self.category, brand=self.brand,
            title="Test Phone", slug="test-phone", status="ACTIVE"
        )
        self.variant = ProductVariant.objects.create(
            product=self.product, sku="SKU-001", mrp=Decimal("1000.00"), selling_price=Decimal("800.00")
        )
        Inventory.objects.create(variant=self.variant, stock_qty=10)

    def test_checkout_applies_coupon_and_deducts_inventory(self):
        coupon = Coupon.objects.create(
            code="SAVE10", discount_type="PERCENTAGE", discount_value=Decimal("10.00"), is_active=True
        )
        cart = Cart.objects.create(user=self.customer, coupon=coupon)
        CartItem.objects.create(cart=cart, variant=self.variant, quantity=2)

        self.client.force_authenticate(user=self.customer)
        res = self.client.post("/api/v1/orders/checkout/", {"payment_method": "COD"}, format="json")
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        # 2 * 800 = 1600; 10% off = 1440.00
        self.assertEqual(Decimal(res.data["total_amount"]), Decimal("1440.00"))
        self.variant.inventory.refresh_from_db()
        self.assertEqual(self.variant.inventory.stock_qty, 8)

    def test_return_rejects_other_users_order_item(self):
        cart = Cart.objects.create(user=self.customer)
        CartItem.objects.create(cart=cart, variant=self.variant, quantity=1)
        self.client.force_authenticate(user=self.customer)
        order_res = self.client.post("/api/v1/orders/checkout/", {"payment_method": "COD"}, format="json")
        sub_order_id = order_res.data["sub_orders"][0]["id"]
        item_id = order_res.data["sub_orders"][0]["items"][0]["id"]

        self.client.force_authenticate(user=self.other_user)
        ret_res = self.client.post(
            "/api/v1/returns/",
            {"sub_order": sub_order_id, "order_item": item_id, "reason": "Damaged", "return_type": "REFUND"},
            format="json",
        )
        self.assertEqual(ret_res.status_code, status.HTTP_400_BAD_REQUEST)
