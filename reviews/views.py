from rest_framework import generics, permissions, serializers
from .models import ProductReview


class ProductReviewSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = ProductReview
        fields = ("id", "product", "user_name", "rating", "title", "comment", "is_verified_purchase", "created_at")
        read_only_fields = ("id", "user_name", "is_verified_purchase", "created_at")


class ReviewCreateView(generics.CreateAPIView):
    permission_classes = (permissions.IsAuthenticated,)
    serializer_class = ProductReviewSerializer

    def perform_create(self, serializer):
        from orders.models import OrderItem
        product = serializer.validated_data["product"]
        has_purchased = OrderItem.objects.filter(
            sub_order__order__user=self.request.user,
            variant__product=product,
            sub_order__status="DELIVERED",
        ).exists()
        serializer.save(user=self.request.user, is_verified_purchase=has_purchased)


class ProductReviewListView(generics.ListAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = ProductReviewSerializer

    def get_queryset(self):
        return ProductReview.objects.filter(product__slug=self.kwargs["slug"]).select_related("user").order_by("-created_at")
