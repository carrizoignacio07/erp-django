from django import forms

from .models import Material


class MaterialForm(forms.ModelForm):
    class Meta:
        model = Material
        fields = [
            "id_material",
            "name",
            "description",
            "unit",
            "material_type",
            "status",
        ]
        widgets = {"description": forms.Textarea(attrs={"rows": 3})}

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
        label="Material CSV File",
        help_text="The file must contain headers that match the model fields.",
    )
