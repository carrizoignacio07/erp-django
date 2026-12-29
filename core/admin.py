from django.contrib import admin

from .models import Currency, Status


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ("code", "name", "symbol", "is_active")
    list_filter = ("is_active",)
    search_fields = ("code", "name")


@admin.register(Status)
class StatusAdmin(admin.ModelAdmin):
    list_display = ("name", "is_active")
