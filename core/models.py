from django.db import models


class Currency(models.Model):
    code = models.CharField(
        max_length=3, primary_key=True, verbose_name="ISO 4217 code"
    )
    name = models.CharField(max_length=100, verbose_name="Name")
    symbol = models.CharField(max_length=10, blank=True, verbose_name="Symbol")
    is_active = models.BooleanField(default=True, verbose_name="Is Active?")

    class Meta:
        ordering = ["code"]
        verbose_name = "Currency"
        verbose_name_plural = "Currencies"

    def __str__(self):
        return f"{self.code} - {self.name}"


class Status(models.Model):
    name = models.CharField(max_length=50, unique=True, verbose_name="Status Name")
    is_active = models.BooleanField(default=True, verbose_name="Is Active?")
    class Meta:
        verbose_name = "Status"
        verbose_name_plural = "Statuses"
    def __str__(self):
        return self.name
