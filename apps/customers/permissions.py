from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.permissions import Role, user_has_any_role


class CustomerAccessPermission(BasePermission):
    def has_permission(self, request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE":
            return user_has_any_role(request.user, Role.ADMIN)
        return user_has_any_role(request.user, Role.MANAGER, Role.ADMIN)
