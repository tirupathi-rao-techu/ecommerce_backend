from django.db.models import Q
from rest_framework import generics, permissions, status, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsAdmin, IsSeller
from sellers.models import SellerProfile, VerificationStatus
from .models import Brand, Category, Product, ProductStatus
from .serializers import (
    BrandSerializer,
    CategorySerializer,
    ProductSerializer,
    SellerProductCreateSerializer,
)


class PublicCategoryListView(generics.ListAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = CategorySerializer
    queryset = Category.objects.filter(is_active=True).order_by("name")


class PublicProductListView(generics.ListAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = ProductSerializer

    def get_queryset(self):
        qs = Product.objects.filter(status=ProductStatus.ACTIVE).select_related("category", "brand", "seller").prefetch_related("variants__inventory", "images")
        q = self.request.query_params.get("q")
        category = self.request.query_params.get("category")
        brand = self.request.query_params.get("brand")
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(description__icontains=q))
        if category:
            qs = qs.filter(category__slug=category)
        if brand:
            qs = qs.filter(brand__slug=brand)
        return qs.order_by("-created_at")


class PublicProductDetailView(generics.RetrieveAPIView):
    permission_classes = (permissions.AllowAny,)
    serializer_class = ProductSerializer
    lookup_field = "slug"
    queryset = Product.objects.filter(status=ProductStatus.ACTIVE).select_related("category", "brand", "seller").prefetch_related("variants__inventory", "images")


class SellerProductListCreateView(generics.ListCreateAPIView):
    permission_classes = (IsSeller,)

    def get_serializer_class(self):
        return SellerProductCreateSerializer if self.request.method == "POST" else ProductSerializer

    def get_queryset(self):
        return Product.objects.filter(seller__user=self.request.user).prefetch_related("variants__inventory", "images").order_by("-created_at")

    def create(self, request, *args, **kwargs):
        seller = SellerProfile.objects.filter(user=request.user, verification_status=VerificationStatus.APPROVED).first()
        if not seller:
            return Response({"detail": "Your seller account must be APPROVED to add products."}, status=status.HTTP_403_FORBIDDEN)
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        product = serializer.save(seller=seller)
        return Response(ProductSerializer(product).data, status=status.HTTP_201_CREATED)


class AdminCategoryViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAdmin,)
    serializer_class = CategorySerializer
    queryset = Category.objects.all().order_by("name")


class AdminBrandViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAdmin,)
    serializer_class = BrandSerializer
    queryset = Brand.objects.all().order_by("name")


class AdminProductModerationListView(generics.ListAPIView):
    permission_classes = (IsAdmin,)
    serializer_class = ProductSerializer

    def get_queryset(self):
        status_param = self.request.query_params.get("status", ProductStatus.PENDING_APPROVAL)
        return Product.objects.filter(status=status_param).select_related("category", "brand", "seller").prefetch_related("variants__inventory")


class AdminProductModerateView(APIView):
    permission_classes = (IsAdmin,)

    def post(self, request, pk):
        product = Product.objects.filter(pk=pk).first()
        if not product:
            return Response({"detail": "Product not found."}, status=status.HTTP_404_NOT_FOUND)
        new_status = request.data.get("status")
        if new_status not in [ProductStatus.ACTIVE, ProductStatus.REJECTED]:
            return Response({"detail": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST)
        product.status = new_status
        product.rejection_reason = request.data.get("rejection_reason", "")
        product.save()
        return Response(ProductSerializer(product).data)
