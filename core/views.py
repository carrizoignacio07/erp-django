
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from users.models import UserRole


@login_required
def dashboard_view(request):
    user = request.user
    user_roles = UserRole.objects.filter(user=user).select_related('role')

    permissions = {
        "customers": 0,
        "suppliers": 0,
        "materials": 0,
        "purchases": 0,
        "sales": 0,
        "inventory": 0,
        "accounting": 0,
        "reporting": 0,
    }

    for user_role in user_roles:
        role = user_role.role

        for module in permissions:
            current_permission = getattr(role, module)

            if current_permission > permissions[module]:
                permissions[module] = current_permission

    context = {
        "user": user,
        "permissions": permissions,
        "roles": [ur.role.role_name for ur in user_roles],
    }

    return render(request, "core/dashboard.html", context)
