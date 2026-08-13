from rest_framework import (
    permissions,
)


class IsNormalUser(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user and (not request.user.is_superuser) and (not request.user.is_staff)
