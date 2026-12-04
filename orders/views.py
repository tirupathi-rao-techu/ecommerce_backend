import uuid
from collections import defaultdict
from decimal import Decimal
from django.db import transaction
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsAdmin, IsSeller
from cart.models import Cart
from inventory.models import Inventory
from payments.models import Payment
from .models import Order, OrderItem, SubOrder, SubOrderStatus
from .serializers import OrderSerializer, SubOrderSerializer


class CheckoutView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    @transaction.atomic
    def post(self, request):
        cart = Cart.objects.filter(user=request.user).prefetch_related("items__variant__product__seller", "items__variant__inventory").first()
        if not cart or not cart.items.filter(saved_for_later=False).exists():
            return Response({"detail": "Cart is empty."}, status=status.HTTP_400_BAD_REQUEST)

        active_items = list(cart.items.filter(saved_for_later=False))
        shipping_address = request.data.get("shipping_address", {"address": "Default Address"})
        payment_method = request.data.get("payment_method", "COD")

        seller_groups = defaultdict(list)
        total_amount = Decimal("0.00")

        for ci in active_items:
            inv = Inventory.objects.select_for_update().get(pk=ci.variant.inventory.pk)
            if inv.available_qty < ci.quantity:
                return Response({"detail": f"Insufficient stock for {ci.variant.sku}."}, status=status.HTTP_400_BAD_REQUEST)
            inv.stock_qty -= ci.quantity
            inv.save()
            seller_groups[ci.variant.product.seller].append(ci)
            total_amount += ci.variant.selling_price * ci.quantity

        if cart.coupon and cart.coupon.is_active and total_amount >= cart.coupon.min_order_amount:
            if cart.coupon.discount_type == "PERCENTAGE":
                discount = (total_amount * cart.coupon.discount_value) / Decimal("100.00")
                if cart.coupon.max_discount:
                    discount = min(discount, cart.coupon.max_discount)
            else:
                discount = cart.coupon.discount_value
            total_amount = max(Decimal("0.00"), total_amount - discount)

        order = Order.objects.create(
            order_number=f"OD{uuid.uuid4().hex[:10].upper()}",
            user=request.user,
            shipping_address=shipping_address,
            total_amount=total_amount,
            payment_method=payment_method,
            payment_status="PAID" if payment_method == "ONLINE" else "PENDING",
        )

        Payment.objects.create(
            order=order,
            gateway="SIMULATED" if payment_method == "ONLINE" else "COD",
            amount=total_amount,
            status=order.payment_status,
        )

        for idx, (seller, items) in enumerate(seller_groups.items(), start=1):
            sub_total = sum((i.variant.selling_price * i.quantity for i in items), Decimal("0.00"))
            sub = SubOrder.objects.create(
                order=order,
                seller=seller,
                sub_order_number=f"{order.order_number}-{idx}",
                subtotal=sub_total,
            )
            for i in items:
                OrderItem.objects.create(
                    sub_order=sub,
                    variant=i.variant,
                    product_title=i.variant.product.title,
                    sku=i.variant.sku,
                    quantity=i.quantity,
                    unit_price=i.variant.selling_price,
                    total_price=i.variant.selling_price * i.quantity,
                )

        cart.items.filter(saved_for_later=False).delete()
        cart.coupon = None
        cart.save()

        return Response(OrderSerializer(order).data, status=status.HTTP_201_CREATED)


class CustomerOrderListView(generics.ListAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = OrderSerializer

    def get_queryset(self):
        return Order.objects.filter(user=self.request.user).prefetch_related("sub_orders__items", "sub_orders__seller").order_by("-created_at")


class CustomerSubOrderCancelView(APIView):
    permission_classes = (permissions.IsAuthenticated,)

    @transaction.atomic
    def post(self, request, pk):
        sub = SubOrder.objects.filter(pk=pk, order__user=request.user).prefetch_related("items__variant__inventory").first()
        if not sub:
            return Response({"detail": "SubOrder not found."}, status=status.HTTP_404_NOT_FOUND)
        if sub.status not in [SubOrderStatus.PLACED, SubOrderStatus.CONFIRMED, SubOrderStatus.PACKED]:
            return Response({"detail": "Cannot cancel after shipment."}, status=status.HTTP_400_BAD_REQUEST)
        for item in sub.items.all():
            inv = item.variant.inventory
            inv.stock_qty += item.quantity
            inv.save()
        sub.status = SubOrderStatus.CANCELLED
        sub.save()
        return Response(SubOrderSerializer(sub).data)


class SellerOrderListView(generics.ListAPIView):
    permission_classes = (IsSeller,)
    serializer_class = SubOrderSerializer

    def get_queryset(self):
        return SubOrder.objects.filter(seller__user=self.request.user).prefetch_related("items").order_by("-created_at")


class SellerOrderActionView(APIView):
    permission_classes = (IsSeller,)

    def post(self, request, pk, action):
        sub = SubOrder.objects.filter(pk=pk, seller__user=request.user).first()
        if not sub:
            return Response({"detail": "Order not found."}, status=status.HTTP_404_NOT_FOUND)
        if action == "confirm" and sub.status == SubOrderStatus.PLACED:
            sub.status = SubOrderStatus.CONFIRMED
        elif action == "pack" and sub.status in [SubOrderStatus.PLACED, SubOrderStatus.CONFIRMED]:
            sub.status = SubOrderStatus.READY_FOR_PICKUP
        else:
            return Response({"detail": "Invalid state transition."}, status=status.HTTP_400_BAD_REQUEST)
        sub.save()
        return Response(SubOrderSerializer(sub).data)


class AdminOrderListView(generics.ListAPIView):
    permission_classes = (IsAdmin,)
    serializer_class = OrderSerializer
    queryset = Order.objects.prefetch_related("sub_orders__items", "sub_orders__seller").order_by("-created_at")
