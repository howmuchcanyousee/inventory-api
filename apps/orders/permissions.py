from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.permissions import Role, user_has_any_role

ORDER_EDITOR_ROLES = (Role.SALES, Role.MANAGER, Role.ADMIN)


class OrderAccessPermission(BasePermission):
    def has_permission(self, request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE":
            return user_has_any_role(request.user, Role.ADMIN)
        return user_has_any_role(request.user, *ORDER_EDITOR_ROLES)


class OrderItemAccessPermission(BasePermission):
    def has_permission(self, request, view) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and user_has_any_role(request.user, *ORDER_EDITOR_ROLES)
        )
