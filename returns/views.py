from rest_framework import generics, permissions, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsLogisticsManager
from .models import ReturnRequest


class ReturnRequestSerializer(serializers.ModelSerializer):
    class Meta:
        model = ReturnRequest
        fields = ("id", "sub_order", "order_item", "reason", "return_type", "status", "refund_amount", "created_at")
        read_only_fields = ("id", "status", "refund_amount", "created_at")


class ReturnListCreateView(generics.ListCreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ReturnRequestSerializer

    def get_queryset(self):
        return ReturnRequest.objects.filter(user=self.request.user).order_by("-created_at")

    def perform_create(self, serializer):
        item = serializer.validated_data["order_item"]
        sub_order = serializer.validated_data["sub_order"]
        if item.sub_order_id != sub_order.id or sub_order.order.user_id != self.request.user.id:
            raise serializers.ValidationError({"order_item": "Order item does not belong to this user or sub-order."})
        serializer.save(user=self.request.user, refund_amount=item.total_price)


class ReturnQCView(APIView):
    permission_classes = (IsLogisticsManager,)

    def post(self, request, pk):
        ret = ReturnRequest.objects.filter(pk=pk).first()
        if not ret:
            return Response({"detail": "Return not found."}, status=status.HTTP_404_NOT_FOUND)
        passed = bool(request.data.get("passed", True))
        ret.status = "REFUNDED" if passed else "QC_FAILED"
        ret.save()
        return Response(ReturnRequestSerializer(ret).data)
