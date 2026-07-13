class Role:
    MANAGER = "manager"
    SALES = "sales"
    ADMIN = "admin"


def user_has_any_role(user, *roles: str) -> bool:
    if not user or not user.is_authenticated:
        return False
    if user.is_superuser:
        return True
    return user.groups.filter(name__in=roles).exists()
