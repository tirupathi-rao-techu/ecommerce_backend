from rest_framework import serializers
from .models import SellerProfile


class SellerProfileSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source="user.email", read_only=True)
    user_name = serializers.CharField(source="user.full_name", read_only=True)

    class Meta:
        model = SellerProfile
        fields = (
            "id",
            "user_email",
            "user_name",
            "store_name",
            "gstin",
            "pan_number",
            "bank_account_number",
            "ifsc_code",
            "bank_name",
            "pickup_address",
            "pickup_pincode",
            "kyc_document",
            "verification_status",
            "admin_remarks",
            "verified_at",
            "created_at",
        )
        read_only_fields = ("id", "verification_status", "admin_remarks", "verified_at", "created_at")


class SellerReviewSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=["APPROVED", "REJECTED", "SUSPENDED"])
    remarks = serializers.CharField(required=False, allow_blank=True, default="")
