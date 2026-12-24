from django.conf import settings
from django.db import models


class Country(models.Model):
    code = models.CharField(max_length=2, primary_key=True, verbose_name="ISO code")
    name = models.CharField(max_length=100, unique=True, verbose_name="Country")

    class Meta:
        ordering = ["name"]
        verbose_name = "Country"
        verbose_name_plural = "Countries"

    def __str__(self):
        return self.name


class Region(models.Model):
    country = models.ForeignKey(
        Country, on_delete=models.CASCADE, related_name="regions"
    )
    code = models.CharField(max_length=10, blank=True, verbose_name="Region code")
    name = models.CharField(max_length=100, verbose_name="State/Province")

    class Meta:
        ordering = ["name"]
        constraints = [
            models.UniqueConstraint(
                fields=["country", "name"], name="unique_region_name_per_country"
            ),
            models.UniqueConstraint(
                fields=["country", "code"],
                condition=~models.Q(code=""),
                name="unique_region_code_per_country",
            ),
        ]
        verbose_name = "State/Province"
        verbose_name_plural = "States/Provinces"

    def __str__(self):
        return f"{self.name}, {self.country.name}"


class Supplier(models.Model):
    id_supplier = models.CharField(max_length=50, unique=True, verbose_name="Supplier ID")
    legal_name = models.CharField(max_length=100, blank=True, verbose_name="Legal Name")
    name = models.CharField(max_length=100, verbose_name="Name")
    tax_id = models.CharField(max_length=30, verbose_name="Tax ID")
    country = models.ForeignKey(
        Country,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        verbose_name="Country",
    )
    state_province = models.ForeignKey(
        Region,
        null=True,
        blank=True,
        on_delete=models.PROTECT,
        verbose_name="State/Province",
    )
    city = models.CharField(max_length=108, verbose_name="City")
    address = models.CharField(max_length=150, verbose_name="Address")
    zip_code = models.IntegerField(verbose_name="zip Code")
    phone = models.IntegerField(verbose_name="Phone")
    email = models.EmailField(max_length=150, verbose_name="Email")
    contact_name = models.CharField(max_length=150, verbose_name="Contact name")
    contact_role = models.CharField(max_length=150, verbose_name="Contact role")
    category = models.CharField(max_length=150, verbose_name="Category")
    payment_terms = models.CharField(max_length=150, verbose_name="Payment terms")
    currency = models.CharField(max_length=150, verbose_name="Currency")
    payment_method = models.CharField(max_length=150, verbose_name="Payment method")
    bank_account = models.CharField(max_length=150, verbose_name="Payment terms")
    status = models.CharField(max_length=50, verbose_name="Status")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)

    class Meta:
        verbose_name = "Supplier"
        verbose_name_plural = "Suppliers"

    def __str__(self):
        return self.name
