import csv

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Max
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from users.models import UserRole

from .forms import SupplierForm
from .models import Supplier


def _supplier_permission(user):
    return (
        UserRole.objects.filter(user=user).aggregate(permission=Max("role__suppliers"))["permission"]
        or 0
    )


@login_required
def supplier_list(request):
    permission = _supplier_permission(request.user)
    if permission == 0:
        return redirect("dashboard")

    suppliers = Supplier.objects.select_related("created_by").all()
    for parameter, field in (
        ("id_supplier", "id_supplier__icontains"),
        ("name", "name__icontains"),
        ("country", "country__icontains"),
    ):
        value = request.GET.get(parameter)
        if value:
            suppliers = suppliers.filter(**{field: value})
    status = request.GET.get("status")
    if status:
        suppliers = suppliers.filter(status=status)

    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="suppliers.csv"'
        response.write("\ufeff")
        writer = csv.writer(response)
        headers = [
            "ID Supplier", "Legal Name", "Name", "Tax ID", "Country", "State/Province",
            "City", "Address", "Zip Code", "Phone", "Email", "Contact Name",
            "Contact Role", "Category", "Payment Terms", "Currency", "Payment Method",
            "Bank Account", "Status", "Created By", "Created At", "Updated At",
        ]
        writer.writerow(headers)
        for supplier in suppliers:
            writer.writerow([
                supplier.id_supplier, supplier.legal_name, supplier.name, supplier.tax_id,
                supplier.country, supplier.state_province, supplier.city, supplier.address,
                supplier.zip_code, supplier.phone, supplier.email, supplier.contact_name,
                supplier.contact_role, supplier.category, supplier.payment_terms,
                supplier.currency, supplier.payment_method, supplier.bank_account,
                supplier.status, supplier.created_by.username if supplier.created_by else "N/A",
                supplier.created_at.isoformat(), supplier.updated_at.isoformat(),
            ])
        return response

    page_obj = Paginator(suppliers, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "suppliers/suppliers_list.html",
        {"page_obj": page_obj, "permissions_suppliers": permission},
    )


@login_required
def supplier_create(request):
    permission = _supplier_permission(request.user)
    if permission < 2:
        return redirect("suppliers:supplier_list" if permission else "dashboard")

    form = SupplierForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        supplier = form.save(commit=False)
        supplier.created_by = request.user
        supplier.save()
        return redirect("suppliers:supplier_list")
    return render(request, "suppliers/supplier_form.html", {"form": form})


@login_required
def supplier_edit(request, pk):
    permission = _supplier_permission(request.user)
    if permission < 2:
        return redirect("suppliers:supplier_list" if permission else "dashboard")

    supplier = get_object_or_404(Supplier, pk=pk)
    form = SupplierForm(request.POST or None, instance=supplier)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("suppliers:supplier_list")
    return render(
        request,
        "suppliers/supplier_form.html",
        {"form": form, "supplier": supplier},
    )


@login_required
def supplier_delete(request, pk):
    permission = _supplier_permission(request.user)
    if permission < 2:
        return redirect("suppliers:supplier_list" if permission else "dashboard")
    if request.method != "POST":
        return redirect("suppliers:supplier_list")

    get_object_or_404(Supplier, pk=pk).delete()
    return redirect("suppliers:supplier_list")
