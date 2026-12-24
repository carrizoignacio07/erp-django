import csv

from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Max
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from core.csv_import import import_csv
from users.models import UserRole

from .forms import CsvUploadForm, CustomerForm
from .models import Country, Customer


def _customer_permission(user):
    return (
        UserRole.objects.filter(user=user).aggregate(permission=Max("role__customers"))["permission"]
        or 0
    )


@login_required
def customer_list(request):
    permission = _customer_permission(request.user)
    if permission == 0:
        return redirect("dashboard")

    customers = Customer.objects.select_related(
        "country", "state_province", "created_by"
    ).all()
    for parameter, field in (
        ("id_customer", "id_customer__icontains"),
        ("name", "name__icontains"),
    ):
        value = request.GET.get(parameter)
        if value:
            customers = customers.filter(**{field: value})
    country_code = request.GET.get("country")
    if country_code:
        customers = customers.filter(country_id=country_code)
    status = request.GET.get("status")
    if status:
        customers = customers.filter(status=status)

    if request.GET.get("export") == "csv":
        response = HttpResponse(content_type="text/csv; charset=utf-8")
        response["Content-Disposition"] = 'attachment; filename="customers.csv"'
        response.write("\ufeff")
        writer = csv.writer(response)
        headers = [
            "ID Customer", "Legal Name", "Name", "Tax ID", "Country", "State/Province",
            "City", "Address", "Zip Code", "Phone", "Email", "Contact Name",
            "Contact Role", "Category", "Payment Terms", "Currency", "Payment Method",
            "Bank Account", "Status", "Created By", "Created At", "Updated At",
        ]
        writer.writerow(headers)
        for customer in customers:
            writer.writerow([
                customer.id_customer, customer.legal_name, customer.name, customer.tax_id,
                customer.country.name if customer.country else "",
                customer.state_province.name if customer.state_province else "",
                customer.city, customer.address,
                customer.zip_code, customer.phone, customer.email, customer.contact_name,
                customer.contact_role, customer.category, customer.payment_terms,
                customer.currency, customer.payment_method, customer.bank_account,
                customer.status, customer.created_by.username if customer.created_by else "N/A",
                customer.created_at.isoformat(), customer.updated_at.isoformat(),
            ])
        return response

    page_obj = Paginator(customers, 10).get_page(request.GET.get("page"))
    return render(
        request,
        "customers/customers_list.html",
        {
            "page_obj": page_obj,
            "permissions_customers": permission,
            "countries": Country.objects.all(),
        },
    )


@login_required
def customer_create(request):
    permission = _customer_permission(request.user)
    if permission < 2:
        return redirect("customers:customer_list" if permission else "dashboard")

    form = CustomerForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        customer = form.save(commit=False)
        customer.created_by = request.user
        customer.save()
        return redirect("customers:customer_list")
    return render(request, "customers/customer_form.html", {"form": form})


@login_required
def customer_edit(request, pk):
    permission = _customer_permission(request.user)
    if permission < 2:
        return redirect("customers:customer_list" if permission else "dashboard")

    customer = get_object_or_404(Customer, pk=pk)
    form = CustomerForm(request.POST if request.method == "POST" else None, instance=customer)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("customers:customer_list")
    return render(
        request,
        "customers/customer_form.html",
        {"form": form, "customer": customer},
    )


@login_required
def customer_delete(request, pk):
    permission = _customer_permission(request.user)
    if permission < 2:
        return redirect("customers:customer_list" if permission else "dashboard")
    if request.method != "POST":
        return redirect("customers:customer_list")

    get_object_or_404(Customer, pk=pk).delete()
    return redirect("customers:customer_list")


@login_required
def regions_by_country(request):
    if _customer_permission(request.user) == 0:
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
def customer_bulk_create(request):
    permission = _customer_permission(request.user)
    if permission < 2:
        return redirect("customers:customer_list" if permission else "dashboard")

    form = CsvUploadForm(request.POST if request.method == "POST" else None, request.FILES)
    if request.method == "POST" and form.is_valid():
        try:
            report = import_csv(form.cleaned_data["csv_file"], CustomerForm, request.user, "id_customer")
        except (ValueError, csv.Error) as error:
            form.add_error("csv_file", str(error))
        except IntegrityError:
            form.add_error("csv_file", "The records could not be saved because an ID already exists. Please check the file and try again.")
        else:
            return render(request, "customers/customer_bulk_upload.html", {"form": form, **report})
    return render(request, "customers/customer_bulk_upload.html", {"form": form})


@login_required
def download_template_customers(request):
    response = HttpResponse(content_type="text/csv; charset=utf-8")
    response["Content-Disposition"] = 'attachment; filename="customer_template.csv"'
    writer = csv.writer(response)
    writer.writerow(CustomerForm.base_fields.keys())
    return response
