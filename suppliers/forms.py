from django import forms

from .models import Supplier


class SupplierForm(forms.ModelForm):
    class Meta:
        model = Supplier
        fields = [
            "id_supplier", "legal_name", "name", "tax_id", "country",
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


class CsvUploadForm(forms.Form):
    csv_file = forms.FileField(
        label="Supplier CSV File",
        help_text="The file must contain headers that match the model fields.",
    )
