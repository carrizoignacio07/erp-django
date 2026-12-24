from django.contrib import admin

from .models import Country, Region, Supplier


@admin.register(Country)
class CountryAdmin(admin.ModelAdmin):
    list_display = ("name", "code")
    search_fields = ("name", "code")


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("name", "country", "code")
    list_filter = ("country",)
    search_fields = ("name", "country__name", "code")


@admin.register(Supplier)
class SupplierAdmin(admin.ModelAdmin):
    list_display = ("id_supplier", "name", "country", "state_province", "status")
    list_filter = ("country", "state_province", "status")
    search_fields = ("id_supplier", "name", "country__name", "state_province__name")
