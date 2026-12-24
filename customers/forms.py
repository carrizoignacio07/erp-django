from django import forms
from django.urls import reverse_lazy

from .models import Country, Customer, Region


class CountryChoiceField(forms.ModelChoiceField):
    def to_python(self, value):
        if value in self.empty_values:
            return None
        try:
            return super().to_python(value)
        except forms.ValidationError:
            return self.queryset.filter(name__iexact=value).first() or self.invalid_choice(value)

    def invalid_choice(self, value):
        raise forms.ValidationError(
            self.error_messages["invalid_choice"],
            code="invalid_choice",
            params={"value": value},
        )


class RegionChoiceField(forms.ModelChoiceField):
    def to_python(self, value):
        if value in self.empty_values:
            return None
        try:
            return super().to_python(value)
        except forms.ValidationError:
            return self.queryset.filter(code__iexact=value).first() or self.queryset.filter(
                name__iexact=value
            ).first() or self.invalid_choice(value)

    def invalid_choice(self, value):
        raise forms.ValidationError(
            self.error_messages["invalid_choice"],
            code="invalid_choice",
            params={"value": value},
        )


class CustomerForm(forms.ModelForm):
    country = CountryChoiceField(queryset=Country.objects.none())
    state_province = RegionChoiceField(queryset=Region.objects.none())

    class Meta:
        model = Customer
        fields = [
            "id_customer", "legal_name", "name", "tax_id", "country",
            "state_province", "city", "address", "zip_code", "phone", "email",
            "contact_name", "contact_role", "category", "payment_terms", "currency",
            "payment_method", "bank_account", "status",
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = (
                "block w-full rounded-md border border-gray-300 bg-white px-3 py-2 "
                "text-gray-900 shadow-sm focus:border-indigo-500 focus:outline-none focus:ring-2 "
                "focus:ring-indigo-200"
            )
        self.fields["country"].queryset = Country.objects.all()
        self.fields["country"].empty_label = "Select a country"
        self.fields["country"].widget.attrs["data-regions-url"] = reverse_lazy(
            "customers:regions_by_country"
        )
        self.fields["state_province"].empty_label = "Select a country first"
        self.fields["state_province"].required = False

        country_value = None
        if self.is_bound:
            country_value = self.data.get(self.add_prefix("country"))
        elif self.instance and self.instance.pk:
            country_value = self.instance.country_id

        if country_value:
            country = Country.objects.filter(pk=country_value).first()
            if country is None:
                country = Country.objects.filter(name__iexact=country_value).first()
            if country:
                regions = country.regions.all()
                self.fields["state_province"].queryset = regions
                self.fields["state_province"].required = regions.exists()
                if not self.fields["state_province"].required:
                    self.fields["state_province"].empty_label = "No states/provinces available"



class CsvUploadForm(forms.Form):
    csv_file = forms.FileField(
        label="Customer CSV File",
        help_text=(
            "Country and state/province columns can contain their names or catalog codes."
        ),
    )
