import csv

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Max
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from core.csv_import import import_csv
from users.models import UserRole

from .forms import CsvUploadForm, SupplierForm
from .models import Country, Supplier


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

    suppliers = Supplier.objects.select_related(
        "country", "state_province", "created_by"
    ).all()
    for parameter, field in (
        ("id_supplier", "id_supplier__icontains"),
        ("name", "name__icontains"),
    ):
        value = request.GET.get(parameter)
        if value:
            suppliers = suppliers.filter(**{field: value})
    country_code = request.GET.get("country")
    if country_code:
        suppliers = suppliers.filter(country_id=country_code)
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
                supplier.country.name if supplier.country else "",
                supplier.state_province.name if supplier.state_province else "",
                supplier.city, supplier.address,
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
        {
            "page_obj": page_obj,
            "permissions_suppliers": permission,
            "countries": Country.objects.all(),
        },
    )


@login_required
def supplier_create(request):
    permission = _supplier_permission(request.user)
    if permission < 2:
        return redirect("suppliers:supplier_list" if permission else "dashboard")

    form = SupplierForm(request.POST if request.method == "POST" else None)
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
    form = SupplierForm(request.POST if request.method == "POST" else None, instance=supplier)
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


@login_required
def regions_by_country(request):
    if _supplier_permission(request.user) == 0:
        return JsonResponse({"regions": []}, status=403)

    country_code = request.GET.get("country")
    regions = []
    if country_code:
        regions = list(
            Country.objects.filter(pk=country_code)
            .order_by("regions__name")
            .values_list("regions__id", "regions__name", "regions__code")
        )

    return JsonResponse({
        "regions": [
            {"id": region_id, "name": name, "code": code}
            for region_id, name, code in regions
            if region_id is not None
        ]
    })


@login_required
def supplier_bulk_create(request):
    permission = _supplier_permission(request.user)
    if permission < 2:
        return redirect("suppliers:supplier_list" if permission else "dashboard")

    form = CsvUploadForm(request.POST if request.method == "POST" else None, request.FILES)
    if request.method == "POST" and form.is_valid():
        try:
            report = import_csv(form.cleaned_data["csv_file"], SupplierForm, request.user, "id_supplier")
        except (ValueError, csv.Error) as error:
            form.add_error("csv_file", str(error))
        except IntegrityError:
            form.add_error("csv_file", "The records could not be saved because an ID already exists. Please check the file and try again.")
        else:
            return render(request, "suppliers/supplier_bulk_upload.html", {"form": form, **report})
    return render(request, "suppliers/supplier_bulk_upload.html", {"form": form})


@login_required
def download_template_suppliers(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="supplier_template.csv"'
    writer = csv.writer(response)
    writer.writerow(SupplierForm.base_fields.keys())
    return response
