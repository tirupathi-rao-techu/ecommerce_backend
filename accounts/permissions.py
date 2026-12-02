from rest_framework.permissions import BasePermission
from .models import UserRole


class HasRole(BasePermission):
    required_role = None

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == self.required_role
        )


class IsCustomer(HasRole):
    required_role = UserRole.CUSTOMER


class IsSeller(HasRole):
    required_role = UserRole.SELLER


class IsAdmin(HasRole):
    required_role = UserRole.ADMIN


class IsLogisticsManager(HasRole):
    required_role = UserRole.LOGISTICS_MANAGER


class IsDeliveryPartner(HasRole):
    required_role = UserRole.DELIVERY_PARTNER
