from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsSeller
from .models import Inventory


class SellerInventoryUpdateView(APIView):
    permission_classes = (IsSeller,)

    def patch(self, request, variant_id):
        inv = Inventory.objects.filter(variant_id=variant_id, variant__product__seller__user=request.user).first()
        if not inv:
            return Response({"detail": "Inventory record not found."}, status=status.HTTP_404_NOT_FOUND)
        stock_qty = request.data.get("stock_qty")
        try:
            parsed_qty = int(stock_qty)
        except (TypeError, ValueError):
            return Response({"detail": "Valid stock_qty required."}, status=status.HTTP_400_BAD_REQUEST)
        if parsed_qty < 0:
            return Response({"detail": "Valid stock_qty required."}, status=status.HTTP_400_BAD_REQUEST)
        inv.stock_qty = parsed_qty
        inv.save()
        return Response({"variant_id": str(variant_id), "stock_qty": inv.stock_qty, "available_qty": inv.available_qty})
