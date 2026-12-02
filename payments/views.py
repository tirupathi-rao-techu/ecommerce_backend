from django.utils import timezone
from rest_framework import generics, serializers, status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsAdmin, IsSeller
from .models import SellerLedger


class SellerLedgerSerializer(serializers.ModelSerializer):
    sub_order_number = serializers.CharField(source="sub_order.sub_order_number", read_only=True)

    class Meta:
        model = SellerLedger
        fields = ("id", "sub_order_number", "gross_amount", "commission_fee", "net_payable", "payout_status", "settled_at", "created_at")


class SellerPayoutListView(generics.ListAPIView):
    permission_classes = (IsSeller,)
    serializer_class = SellerLedgerSerializer

    def get_queryset(self):
        return SellerLedger.objects.filter(seller__user=self.request.user).order_by("-created_at")


class AdminSettlePayoutView(APIView):
    permission_classes = (IsAdmin,)

    def post(self, request, pk):
        entry = SellerLedger.objects.filter(pk=pk).first()
        if not entry:
            return Response({"detail": "Ledger entry not found."}, status=status.HTTP_404_NOT_FOUND)
        entry.payout_status = "SETTLED"
        entry.settled_at = timezone.now()
        entry.save()
        return Response(SellerLedgerSerializer(entry).data)
