from decimal import Decimal
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsAdmin
from catalog.models import ProductVariant
from .models import Cart, CartItem, Coupon, Wishlist
from .serializers import CartItemSerializer, CouponSerializer, WishlistSerializer


def _get_cart_payload(cart):
    active_items = cart.items.filter(saved_for_later=False).select_related("variant__product__seller")
    saved_items = cart.items.filter(saved_for_later=True).select_related("variant__product__seller")

    total_mrp = sum((item.variant.mrp * item.quantity for item in active_items), Decimal("0.00"))
    subtotal = sum((item.variant.selling_price * item.quantity for item in active_items), Decimal("0.00"))
    total_discount = total_mrp - subtotal

    coupon_discount = Decimal("0.00")
    if cart.coupon and cart.coupon.is_active and subtotal >= cart.coupon.min_order_amount:
        if cart.coupon.discount_type == "PERCENTAGE":
            coupon_discount = (subtotal * cart.coupon.discount_value) / Decimal("100")
            if cart.coupon.max_discount:
                coupon_discount = min(coupon_discount, cart.coupon.max_discount)
        else:
            coupon_discount = min(cart.coupon.discount_value, subtotal)

    delivery_fee = Decimal("0.00") if subtotal >= Decimal("500.00") or subtotal == Decimal("0.00") else Decimal("40.00")
    final_payable = max(Decimal("0.00"), subtotal - coupon_discount + delivery_fee)

    return {
        "items": CartItemSerializer(active_items, many=True).data,
        "saved_for_later": CartItemSerializer(saved_items, many=True).data,
        "coupon_code": cart.coupon.code if cart.coupon else None,
        "price_details": {
            "total_mrp": str(total_mrp),
            "total_discount": str(total_discount),
            "coupon_discount": str(coupon_discount),
            "delivery_fee": str(delivery_fee),
            "final_payable": str(final_payable),
        },
    }


class CartView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        return Response(_get_cart_payload(cart))


class CartItemAddView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        variant_id = request.data.get("variant")
        qty = int(request.data.get("quantity", 1))
        variant = ProductVariant.objects.filter(pk=variant_id, is_active=True).first()
        if not variant:
            return Response({"detail": "Variant not found."}, status=status.HTTP_404_NOT_FOUND)
        item, created = CartItem.objects.get_or_create(cart=cart, variant=variant, defaults={"quantity": qty})
        if not created:
            item.quantity += qty
            item.saved_for_later = False
            item.save()
        return Response(_get_cart_payload(cart), status=status.HTTP_201_CREATED)


class CartItemDetailView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def patch(self, request, pk):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        item = CartItem.objects.filter(pk=pk, cart=cart).first()
        if not item:
            return Response({"detail": "Item not found."}, status=status.HTTP_404_NOT_FOUND)
        if "quantity" in request.data:
            item.quantity = max(1, int(request.data["quantity"]))
        if "saved_for_later" in request.data:
            item.saved_for_later = bool(request.data["saved_for_later"])
        item.save()
        return Response(_get_cart_payload(cart))

    def delete(self, request, pk):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        CartItem.objects.filter(pk=pk, cart=cart).delete()
        return Response(_get_cart_payload(cart))


class ApplyCouponView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        code = request.data.get("code", "").strip().upper()
        coupon = Coupon.objects.filter(code=code, is_active=True).first()
        if not coupon:
            return Response({"detail": "Invalid or expired coupon."}, status=status.HTTP_400_BAD_REQUEST)
        cart.coupon = coupon
        cart.save()
        return Response(_get_cart_payload(cart))


class RemoveCouponView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        cart, _ = Cart.objects.get_or_create(user=request.user)
        cart.coupon = None
        cart.save()
        return Response(_get_cart_payload(cart))


class WishlistListCreateView(generics.ListCreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = WishlistSerializer

    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user).select_related("product")

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class WishlistDeleteView(generics.DestroyAPIView):
    permission_classes = (permissions.IsAuthenticated,)

    def get_queryset(self):
        return Wishlist.objects.filter(user=self.request.user)


class AdminCouponViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAdmin,)
    serializer_class = CouponSerializer
    queryset = Coupon.objects.all().order_by("-created_at")
