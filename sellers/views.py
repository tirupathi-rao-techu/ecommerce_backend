from django.utils import timezone
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from accounts.permissions import IsAdmin, IsSeller
from .models import SellerProfile, VerificationStatus
from .serializers import SellerProfileSerializer, SellerReviewSerializer


class SellerProfileView(APIView):
    permission_classes = (IsSeller,)

    def get(self, request):
        profile = SellerProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response({"detail": "KYC profile not submitted yet."}, status=status.HTTP_404_NOT_FOUND)
        return Response(SellerProfileSerializer(profile).data)

    def post(self, request):
        if SellerProfile.objects.filter(user=request.user).exists():
            return Response({"detail": "Profile already exists. Use PATCH to update."}, status=status.HTTP_400_BAD_REQUEST)
        serializer = SellerProfileSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def patch(self, request):
        profile = SellerProfile.objects.filter(user=request.user).first()
        if not profile:
            return Response({"detail": "Profile not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = SellerProfileSerializer(profile, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save(verification_status=VerificationStatus.PENDING)
        return Response(serializer.data)


class AdminSellerListView(generics.ListAPIView):
    permission_classes = (IsAdmin,)
    serializer_class = SellerProfileSerializer

    def get_queryset(self):
        qs = SellerProfile.objects.select_related("user").order_by("-created_at")
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(verification_status=status_filter)
        return qs


class AdminSellerReviewView(APIView):
    permission_classes = (IsAdmin,)

    def post(self, request, pk):
        profile = SellerProfile.objects.filter(pk=pk).first()
        if not profile:
            return Response({"detail": "Seller not found."}, status=status.HTTP_404_NOT_FOUND)
        serializer = SellerReviewSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_status = serializer.validated_data["status"]
        profile.verification_status = new_status
        profile.admin_remarks = serializer.validated_data.get("remarks", "")
        profile.verified_at = timezone.now() if new_status == VerificationStatus.APPROVED else None
        profile.save()
        return Response(SellerProfileSerializer(profile).data)
