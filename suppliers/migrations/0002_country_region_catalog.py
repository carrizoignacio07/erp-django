import json
from pathlib import Path

import django.db.models.deletion
from django.db import migrations, models


def load_country_regions(apps, schema_editor):
    database = schema_editor.connection.alias
    Country = apps.get_model("suppliers", "Country")
    Region = apps.get_model("suppliers", "Region")
    data_path = Path(__file__).resolve().parents[1] / "data" / "country-region-data.json"
    with data_path.open(encoding="utf-8") as data_file:
        catalog = json.load(data_file)

    Country.objects.using(database).bulk_create(
        [
            Country(code=entry["countryShortCode"], name=entry["countryName"])
            for entry in catalog
        ],
        batch_size=500,
    )
    Region.objects.using(database).bulk_create(
        [
            Region(
                country_id=entry["countryShortCode"],
                name=region["name"],
                code=region.get("shortCode") or "",
            )
            for entry in catalog
            for region in entry["regions"]
        ],
        batch_size=500,
    )


class Migration(migrations.Migration):
    dependencies = [
        ("suppliers", "0001_initial"),
    ]

    operations = [
        migrations.RemoveField(model_name="supplier", name="country"),
        migrations.RemoveField(model_name="supplier", name="state_province"),
        migrations.CreateModel(
            name="Country",
            fields=[
                (
                    "code",
                    models.CharField(
                        max_length=2, primary_key=True, serialize=False,
                        verbose_name="ISO code",
                    ),
                ),
                (
                    "name",
                    models.CharField(max_length=100, unique=True, verbose_name="Country"),
                ),
            ],
            options={
                "verbose_name": "Country",
                "verbose_name_plural": "Countries",
                "ordering": ["name"],
            },
        ),
        migrations.CreateModel(
            name="Region",
            fields=[
                (
                    "id",
                    models.BigAutoField(
                        auto_created=True, primary_key=True, serialize=False, verbose_name="ID"
                    ),
                ),
                ("code", models.CharField(blank=True, max_length=10, verbose_name="Region code")),
                ("name", models.CharField(max_length=100, verbose_name="State/Province")),
                (
                    "country",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="regions",
                        to="suppliers.country",
                    ),
                ),
            ],
            options={
                "verbose_name": "State/Province",
                "verbose_name_plural": "States/Provinces",
                "ordering": ["name"],
            },
        ),
        migrations.AddConstraint(
            model_name="region",
            constraint=models.UniqueConstraint(
                fields=("country", "name"), name="unique_region_name_per_country"
            ),
        ),
        migrations.AddConstraint(
            model_name="region",
            constraint=models.UniqueConstraint(
                condition=~models.Q(code=""),
                fields=("country", "code"),
                name="unique_region_code_per_country",
            ),
        ),
        migrations.AddField(
            model_name="supplier",
            name="country",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                to="suppliers.country",
                verbose_name="Country",
            ),
        ),
        migrations.AddField(
            model_name="supplier",
            name="state_province",
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.PROTECT,
                to="suppliers.region",
                verbose_name="State/Province",
            ),
        ),
        migrations.RunPython(load_country_regions, migrations.RunPython.noop),
    ]
