from rest_framework.permissions import SAFE_METHODS, BasePermission

from apps.accounts.permissions import Role, user_has_any_role


class TaskAccessPermission(BasePermission):
    def has_permission(self, request, view) -> bool:
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        if request.method == "POST":
            return user_has_any_role(request.user, Role.MANAGER, Role.ADMIN)
        if request.method == "DELETE":
            return user_has_any_role(request.user, Role.ADMIN)
        return True

    def has_object_permission(self, request, view, obj) -> bool:
        if request.method in SAFE_METHODS:
            return True
        if request.method == "DELETE":
            return user_has_any_role(request.user, Role.ADMIN)
        return bool(
            obj.assigned_to_id == request.user.id
            or user_has_any_role(request.user, Role.MANAGER, Role.ADMIN)
        )
