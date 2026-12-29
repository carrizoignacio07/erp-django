import json
from decimal import Decimal, InvalidOperation

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_POST

from core.models import Currency
from materials.models import Material, Unit
from suppliers.models import Supplier

from .models import LinesPurchaseOrder, OrderStatus, PurchaseOrder


def get_supplier_details(request, supplier_id):
    supplier = get_object_or_404(Supplier, id_supplier=supplier_id)
    return JsonResponse(
        {
            "id_supplier": supplier.id_supplier,
            "name": supplier.name,
            "legal_name": supplier.legal_name,
            "tax_id": supplier.tax_id,
            "address": supplier.address,
            "city": supplier.city,
            "state_province": str(supplier.state_province or ""),
            "country": supplier.country.name if supplier.country else "",
            "zip_code": supplier.zip_code,
            "phone": supplier.phone,
            "email": supplier.email,
            "contact_name": supplier.contact_name,
            "payment_terms": supplier.payment_terms,
            "currency": supplier.currency,
        }
    )


def get_material_details(request, material_id):
    material = get_object_or_404(Material, id_material=material_id)
    return JsonResponse(
        {
            "id_material": material.id_material,
            "unit": material.unit.symbol,
            "description": material.description,
        }
    )


@login_required
def purchase_order_form(request):
    return render(
        request,
        "purchases/purchase_order_create.html",
        {
            "title": "Create New Purchase Order",
            "suppliers": Supplier.objects.order_by("name"),
            "materials": Material.objects.order_by("name"),
            "units": Unit.objects.order_by("name"),
            "currencies": Currency.objects.filter(is_active=True).order_by("code"),
        },
    )


def _next_purchase_order_id():
    numeric_ids = []
    for value in PurchaseOrder.objects.values_list("id_purchase_order", flat=True):
        try:
            numeric_ids.append(int(value))
        except (TypeError, ValueError):
            continue
    return str(max(numeric_ids, default=0) + 1)


@login_required
@require_POST
@transaction.atomic
def create_purchase_order(request):
    try:
        data = json.loads(request.body)
    except (json.JSONDecodeError, UnicodeDecodeError):
        return JsonResponse({"error": "Request body must contain valid JSON."}, status=400)

    if not isinstance(data, dict):
        return JsonResponse({"error": "Request body must be a JSON object."}, status=400)

    supplier_id = data.get("id_supplier")
    delivery_date = data.get("estimated_delivery_date")
    lines_data = data.get("lines")
    if not supplier_id or not delivery_date or not isinstance(lines_data, list) or not lines_data:
        return JsonResponse(
            {"error": "Supplier, estimated delivery date, and at least one line are required."},
            status=400,
        )

    try:
        delivery_date = PurchaseOrder._meta.get_field("estimated_delivery_date").to_python(delivery_date)
    except (ValidationError, TypeError, ValueError):
        return JsonResponse({"error": "Estimated delivery date must be a valid date."}, status=400)

    supplier = Supplier.objects.filter(id_supplier=supplier_id).first()
    status = OrderStatus.objects.order_by("pk").first()
    if supplier is None:
        return JsonResponse({"error": "Supplier not found."}, status=400)
    if status is None:
        return JsonResponse({"error": "Create an order status before creating a purchase order."}, status=400)

    # Validate and resolve every line before writing the order.
    resolved_lines = []
    for index, line_data in enumerate(lines_data, start=1):
        if not isinstance(line_data, dict):
            return JsonResponse({"error": f"Line {index} must be an object."}, status=400)

        material_id = line_data.get("id_material")
        unit_symbol = line_data.get("unit_material")
        currency_value = line_data.get("currency_supplier")
        try:
            quantity = Decimal(str(line_data.get("quantity")))
            price = Decimal(str(line_data.get("price")))
            position = int(line_data.get("position", index))
        except (InvalidOperation, TypeError, ValueError):
            return JsonResponse({"error": f"Line {index} has an invalid quantity, price, or position."}, status=400)

        if not quantity.is_finite() or quantity <= 0 or not price.is_finite() or price < 0 or position < 1:
            return JsonResponse({"error": f"Line {index} has invalid numeric values."}, status=400)

        material = Material.objects.filter(id_material=material_id).first()
        unit = Unit.objects.filter(symbol=unit_symbol).first()
        currency = Currency.objects.filter(code=currency_value).first()
        if currency is None:
            currency = Currency.objects.filter(symbol=currency_value).first()
        if material is None or unit is None or currency is None:
            return JsonResponse({"error": f"Line {index} references an unknown material, unit, or currency."}, status=400)
        resolved_lines.append((position, material, unit, currency, quantity, price))

    if len({line[0] for line in resolved_lines}) != len(resolved_lines):
        return JsonResponse({"error": "Line positions must be unique."}, status=400)

    order_id = _next_purchase_order_id()
    if len(order_id) > 10:
        return JsonResponse({"error": "Purchase order ID limit reached."}, status=409)

    purchase_order = PurchaseOrder.objects.create(
        id_purchase_order=order_id,
        id_supplier=supplier,
        estimated_delivery_date=delivery_date,
        status=status,
        created_by=request.user if request.user.is_authenticated else None,
    )

    for position, material, unit, currency, quantity, price in resolved_lines:
        line_id = f"{order_id}-{position:03d}"
        LinesPurchaseOrder.objects.create(
            id_purchase_order_line=line_id,
            id_purchase_order=purchase_order,
            id_material=material,
            position=position,
            quantity=quantity,
            unit_material=unit,
            price=price,
            currency_supplier=currency,
            received_quantity=Decimal("0"),
            created_by=request.user if request.user.is_authenticated else None,
        )

    return JsonResponse(
        {
            "success": True,
            "id_purchase_order": order_id,
            "message": f"Purchase order {order_id} created successfully.",
        },
        status=201,
    )
from django.contrib.auth.decorators import login_required
