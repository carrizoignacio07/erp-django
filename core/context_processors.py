from django.db.models import Max

from users.models import UserRole


def get_permissions(request):
    """Expose each authenticated user's highest module permissions to templates."""
    modules = (
        "customers", "suppliers", "materials", "purchases",
        "sales", "inventory", "accounting", "reporting",
    )
    permissions = {module: 0 for module in modules}

    if request.user.is_authenticated:
        permission_values = UserRole.objects.filter(user=request.user).aggregate(
            **{module: Max(f"role__{module}") for module in modules}
        )
        permissions = {module: permission_values[module] or 0 for module in modules}

    return {
        "permissions": permissions,
        **{f"permissions_{module}": value for module, value in permissions.items()},
    }
