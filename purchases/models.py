from django.conf import settings
from django.db import models

from materials.models import Material, Unit
from suppliers.models import Supplier


class OrderStatus(models.Model):
    name = models.CharField(max_length=200, verbose_name="Name")
    symbol = models.CharField(max_length=100, blank=True, verbose_name="Symbol")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )

    class Meta:
        verbose_name = "Order Status"
        verbose_name_plural = "Order Status"

    def __str__(self):
        return self.name


class PurchaseOrder(models.Model):
    id_purchase_order = models.CharField(
        max_length=10, unique=True, verbose_name="ID Purchase Order"
    )
    id_supplier = models.ForeignKey(
        Supplier, on_delete=models.PROTECT, verbose_name="Supplier"
    )
    issue_date = models.DateField(auto_now_add=True)
    estimated_delivery_date = models.DateField(verbose_name="Estimated delivery date")
    status = models.ForeignKey(OrderStatus, on_delete=models.PROTECT, verbose_name="Status")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )

    class Meta:
        verbose_name = "Purchase Order"
        verbose_name_plural = "Purchase Orders"

    def __str__(self):
        return self.id_purchase_order


class LinesPurchaseOrder(models.Model):
    id_purchase_order_line = models.CharField(
        max_length=30, unique=True, verbose_name="ID Purchase Order Line"
    )
    id_purchase_order = models.ForeignKey(
        PurchaseOrder, on_delete=models.PROTECT, verbose_name="Purchase Order"
    )
    id_material = models.ForeignKey(
        Material,
        on_delete=models.PROTECT,
        verbose_name="Material",
        related_name="purchase_order_lines",
    )
    position = models.IntegerField(default=1, verbose_name="Position")
    quantity = models.DecimalField(
        max_digits=12, decimal_places=3, default=0, verbose_name="Quantity"
    )
    unit_material = models.ForeignKey(Unit, on_delete=models.PROTECT, verbose_name="Unit")
    price = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Price")
    currency_supplier = models.ForeignKey("core.Currency", on_delete=models.PROTECT, verbose_name="Currency")
    received_quantity = models.DecimalField(
        max_digits=12,
        decimal_places=3,
        default=0,
        verbose_name="Received Quantity",
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True
    )

    class Meta:
        verbose_name = "Lines Purchase Order"
        verbose_name_plural = "Lines Purchase Orders"
        constraints = [
            models.UniqueConstraint(
                fields=("id_purchase_order", "position"),
                name="unique_purchase_order_line_position",
            )
        ]

    def __str__(self):
        return self.id_purchase_order_line
