from django.contrib import admin

from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):
    list_display = ("id_customer", "name", "country", "state_province", "status")
    list_filter = ("country", "state_province", "status")
    search_fields = ("id_customer", "name", "country__name", "state_province__name")
