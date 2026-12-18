import csv

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Max
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from users.models import UserRole

from .forms import MaterialForm
from .models import Material


def _material_permission(user):
    return (
        UserRole.objects.filter(user=user).aggregate(permission=Max("role__materials"))["permission"]
        or 0
    )


@login_required
def material_list(request):
    permission = _material_permission(request.user)
    if permission == 0:
        return redirect("dashboard")

    materials = Material.objects.select_related("created_by").all()
    for parameter, field in (
        ("id_material", "id_material__icontains"),
        ("name", "name__icontains"),
        ("material_type", "material_type__icontains"),
    ):
        value = request.GET.get(parameter)
        if value:
            materials = materials.filter(**{field: value})

    status = request.GET.get("status")
    if status:
        materials = materials.filter(status=status)

    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="materials.csv"'
        response.write("\ufeff")
        writer = csv.writer(response)
        writer.writerow([
            "ID Material", "Name", "Description", "Unit", "Type", "Status",
            "Created By", "Created At", "Updated At",
        ])
        for material in materials:
            writer.writerow([
                material.id_material, material.name, material.description, material.unit,
                material.material_type, material.status,
                material.created_by.username if material.created_by else "N/A",
                material.created_at.isoformat(), material.updated_at.isoformat(),
            ])
        return response

    page_obj = Paginator(materials, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "materials/materials_list.html",
        {"page_obj": page_obj, "permissions_materials": permission},
    )


@login_required
def material_create(request):
    permission = _material_permission(request.user)
    if permission < 2:
        return redirect("materials:materials_list" if permission else "dashboard")

    form = MaterialForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        material = form.save(commit=False)
        material.created_by = request.user
        material.save()
        return redirect("materials:materials_list")
    return render(request, "materials/material_form.html", {"form": form})


@login_required
def material_edit(request, pk):
    permission = _material_permission(request.user)
    if permission < 2:
        return redirect("materials:materials_list" if permission else "dashboard")

    material = get_object_or_404(Material, pk=pk)
    form = MaterialForm(request.POST or None, instance=material)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("materials:materials_list")
    return render(request, "materials/material_form.html", {"form": form, "material": material})


@login_required
def material_delete(request, pk):
    permission = _material_permission(request.user)
    if permission < 2:
        return redirect("materials:materials_list" if permission else "dashboard")
    if request.method != "POST":
        return redirect("materials:materials_list")

    get_object_or_404(Material, pk=pk).delete()
    return redirect("materials:materials_list")
