import uuid
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsLogisticsManager
from orders.models import SubOrder, SubOrderStatus
from orders.serializers import SubOrderSerializer
from .models import Hub, Manifest, Shipment, TrackingEvent
from .serializers import HubSerializer, ManifestSerializer, ShipmentSerializer


class HubListCreateView(generics.ListCreateAPIView):
    permission_classes = (IsLogisticsManager,)
    serializer_class = HubSerializer
    queryset = Hub.objects.all()


class PickupQueueView(generics.ListAPIView):
    permission_classes = (IsLogisticsManager,)
    serializer_class = SubOrderSerializer

    def get_queryset(self):
        return SubOrder.objects.filter(status=SubOrderStatus.READY_FOR_PICKUP).order_by("created_at")


class ShipmentInscanView(APIView):
    permission_classes = (IsLogisticsManager,)

    def post(self, request, sub_order_id):
        sub = SubOrder.objects.filter(pk=sub_order_id, status=SubOrderStatus.READY_FOR_PICKUP).first()
        if not sub:
            return Response({"detail": "SubOrder not ready for pickup."}, status=status.HTTP_404_NOT_FOUND)
        tracking_id = f"EK{uuid.uuid4().hex[:10].upper()}"
        shipment = Shipment.objects.create(
            sub_order=sub,
            tracking_id=tracking_id,
            origin_hub_id=request.data.get("hub_id"),
            current_hub_id=request.data.get("hub_id"),
            status="PICKED_UP",
        )
        sub.status = SubOrderStatus.SHIPPED
        sub.tracking_number = tracking_id
        sub.save()
        TrackingEvent.objects.create(shipment=shipment, hub_id=request.data.get("hub_id"), status="PICKED_UP", description="Picked up from seller and inscanned at Origin Hub")
        return Response(ShipmentSerializer(shipment).data, status=status.HTTP_201_CREATED)


class ManifestListCreateView(generics.ListCreateAPIView):
    permission_classes = (IsLogisticsManager,)
    serializer_class = ManifestSerializer
    queryset = Manifest.objects.all().order_by("-dispatched_at")

    def perform_create(self, serializer):
        manifest = serializer.save(manifest_code=f"MNF-{uuid.uuid4().hex[:8].upper()}")
        manifest.shipments.update(status="IN_TRANSIT")


class ManifestReceiveView(APIView):
    permission_classes = (IsLogisticsManager,)

    def post(self, request, pk):
        manifest = Manifest.objects.filter(pk=pk).first()
        if not manifest:
            return Response({"detail": "Manifest not found."}, status=status.HTTP_404_NOT_FOUND)
        manifest.status = "RECEIVED"
        manifest.received_at = timezone.now()
        manifest.save()
        for sh in manifest.shipments.all():
            sh.status = "AT_DESTINATION_HUB"
            sh.current_hub = manifest.destination_hub
            sh.save()
            TrackingEvent.objects.create(shipment=sh, hub=manifest.destination_hub, status="AT_DESTINATION_HUB", description=f"Arrived at {manifest.destination_hub.code}")
        return Response(ManifestSerializer(manifest).data)


class TrackShipmentView(generics.RetrieveAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = ShipmentSerializer
    lookup_field = "tracking_id"
    queryset = Shipment.objects.prefetch_related("events")


class ShipmentListView(APIView):
    permission_classes = (IsLogisticsManager,)

    def get(self, request):
        shipments = Shipment.objects.select_related("sub_order").prefetch_related("sub_order__items").order_by("-updated_at")
        data = [
            {
                "id": str(s.id),
                "tracking_id": s.tracking_id,
                "sub_order_number": s.sub_order.sub_order_number,
                "status": s.status,
                "products": ", ".join(i.product_title for i in s.sub_order.items.all()),
            }
            for s in shipments
        ]
        return Response(data)
