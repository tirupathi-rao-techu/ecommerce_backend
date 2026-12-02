from django.db.models import Sum
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsAdmin, IsLogisticsManager, IsSeller
from delivery.models import DeliveryAssignment
from logistics.models import Shipment
from orders.models import Order, SubOrder
from sellers.models import SellerProfile, VerificationStatus


class AdminAnalyticsView(APIView):
    permission_classes = (IsAdmin,)

    def get(self, request):
        gmv = Order.objects.aggregate(total=Sum("total_amount"))["total"] or 0
        return Response({
            "gmv": str(gmv),
            "total_orders": Order.objects.count(),
            "active_sellers": SellerProfile.objects.filter(verification_status=VerificationStatus.APPROVED).count(),
            "pending_sellers": SellerProfile.objects.filter(verification_status=VerificationStatus.PENDING).count(),
        })


class SellerAnalyticsView(APIView):
    permission_classes = (IsSeller,)

    def get(self, request):
        qs = SubOrder.objects.filter(seller__user=request.user)
        revenue = qs.aggregate(total=Sum("subtotal"))["total"] or 0
        return Response({
            "total_revenue": str(revenue),
            "total_sub_orders": qs.count(),
            "delivered_orders": qs.filter(status="DELIVERED").count(),
        })


class LogisticsAnalyticsView(APIView):
    permission_classes = (IsLogisticsManager,)

    def get(self, request):
        return Response({
            "total_shipments": Shipment.objects.count(),
            "in_transit": Shipment.objects.filter(status="IN_TRANSIT").count(),
            "delivered": DeliveryAssignment.objects.filter(status="DELIVERED").count(),
        })
