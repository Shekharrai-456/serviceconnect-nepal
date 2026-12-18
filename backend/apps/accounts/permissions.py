"""Role and verification permission classes."""
from rest_framework.permissions import BasePermission
from apps.accounts.models import UserRole


class IsCustomer(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == UserRole.CUSTOMER
        )


class IsProvider(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == UserRole.PROVIDER
        )


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role == UserRole.ADMIN
        )


class IsEmailVerified(BasePermission):
    message = "Email address must be verified before performing this action."

    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and request.user.email_verified
        )
