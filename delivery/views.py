import random
from django.utils import timezone
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsDeliveryPartner, IsLogisticsManager
from logistics.models import Shipment, TrackingEvent
from orders.models import SubOrderStatus
from .models import DeliveryAssignment, DeliveryPartner
from .serializers import DeliveryAssignmentSerializer, DeliveryPartnerSerializer


class LogisticsRiderListView(generics.ListAPIView):
    permission_classes = (IsLogisticsManager,)
    serializer_class = DeliveryPartnerSerializer
    queryset = DeliveryPartner.objects.select_related("user").filter(is_available=True)


class AssignRiderView(APIView):
    permission_classes = (IsLogisticsManager,)

    def post(self, request):
        ref = str(request.data.get("shipment_id") or "").strip()
        shipment = (
            Shipment.objects.filter(sub_order__sub_order_number=ref).first()
            or Shipment.objects.filter(tracking_id=ref).first()
        )
        if not shipment:
            try:
                shipment = Shipment.objects.filter(pk=ref).first()
            except Exception:
                shipment = None
        partner = DeliveryPartner.objects.filter(pk=request.data.get("partner_id")).first()
        if not shipment or not partner:
            return Response({"detail": "Shipment or Partner not found."}, status=status.HTTP_404_NOT_FOUND)
        otp = f"{random.randint(100000, 999999)}"
        assignment = DeliveryAssignment.objects.create(shipment=shipment, partner=partner, delivery_otp=otp)
        return Response(DeliveryAssignmentSerializer(assignment).data, status=status.HTTP_201_CREATED)


class RiderAvailabilityView(APIView):
    permission_classes = (IsDeliveryPartner,)

    def patch(self, request):
        partner, _ = DeliveryPartner.objects.get_or_create(user=request.user)
        partner.is_available = bool(request.data.get("is_available", not partner.is_available))
        partner.save()
        return Response(DeliveryPartnerSerializer(partner).data)


class RiderAssignmentListView(generics.ListAPIView):
    permission_classes = (IsDeliveryPartner,)
    serializer_class = DeliveryAssignmentSerializer

    def get_queryset(self):
        return DeliveryAssignment.objects.filter(partner__user=self.request.user).select_related("shipment__sub_order__order").order_by("-created_at")


class StartDeliveryView(APIView):
    permission_classes = (IsDeliveryPartner,)

    def post(self, request, pk):
        assignment = DeliveryAssignment.objects.filter(pk=pk, partner__user=request.user).first()
        if not assignment:
            return Response({"detail": "Assignment not found."}, status=status.HTTP_404_NOT_FOUND)
        assignment.status = "OUT_FOR_DELIVERY"
        assignment.save()
        assignment.shipment.status = "OUT_FOR_DELIVERY"
        assignment.shipment.save()
        assignment.shipment.sub_order.status = SubOrderStatus.OUT_FOR_DELIVERY
        assignment.shipment.sub_order.save()
        TrackingEvent.objects.create(shipment=assignment.shipment, status="OUT_FOR_DELIVERY", description="Out for delivery with Ekart Rider")
        return Response(DeliveryAssignmentSerializer(assignment).data)


class CompleteDeliveryView(APIView):
    permission_classes = (IsDeliveryPartner,)

    def post(self, request, pk):
        assignment = DeliveryAssignment.objects.filter(pk=pk, partner__user=request.user).first()
        if not assignment:
            return Response({"detail": "Assignment not found."}, status=status.HTTP_404_NOT_FOUND)
        if request.data.get("otp") != assignment.delivery_otp:
            return Response({"detail": "Invalid Delivery OTP."}, status=status.HTTP_400_BAD_REQUEST)
        assignment.status = "DELIVERED"
        assignment.delivered_at = timezone.now()
        if assignment.shipment.sub_order.order.payment_method == "COD":
            amt = assignment.shipment.sub_order.subtotal
            assignment.cod_collected = amt
            assignment.partner.cod_cash_in_hand += amt
            assignment.partner.save()
        assignment.save()
        assignment.shipment.status = "DELIVERED"
        assignment.shipment.save()
        assignment.shipment.sub_order.status = SubOrderStatus.DELIVERED
        assignment.shipment.sub_order.save()
        TrackingEvent.objects.create(shipment=assignment.shipment, status="DELIVERED", description="Delivered to customer")
        return Response(DeliveryAssignmentSerializer(assignment).data)
