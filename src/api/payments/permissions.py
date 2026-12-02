from rest_framework.permissions import BasePermission

from shop_epower.accounts.models import Role


class IsManagerOrAdmin(BasePermission):
    """
    Разрешает доступ только менеджерам и администраторам.
    """

    def has_permission(self, request, view):
        user = request.user

        return (
            user.is_authenticated
            and user.role in (
                Role.MANAGER,
                Role.ADMIN,
            )
        )