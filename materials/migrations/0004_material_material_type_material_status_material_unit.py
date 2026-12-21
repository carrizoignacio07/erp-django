import django.db.models.deletion
from django.db import migrations, models


def populate_material_references(apps, schema_editor):
    database = schema_editor.connection.alias
    Material = apps.get_model("materials", "Material")
    Unit = apps.get_model("materials", "Unit")
    MaterialType = apps.get_model("materials", "MaterialType")
    Status = apps.get_model("core", "Status")

    materials = Material.objects.using(database)
    if not materials.exists():
        return

    def unspecified_reference(model):
        objects = model.objects.using(database)
        existing = objects.filter(name="Unspecified").first()
        if existing:
            return existing
        symbol = "UNSPEC"
        number = 1
        while objects.filter(symbol=symbol).exists():
            symbol = f"UNSPEC{number}"
            number += 1
        return objects.create(name="Unspecified", symbol=symbol)

    unit = unspecified_reference(Unit)
    material_type = unspecified_reference(MaterialType)
    status, _ = Status.objects.using(database).get_or_create(
        name="Unspecified", defaults={"is_active": False}
    )
    materials.update(unit_id=unit.pk, material_type_id=material_type.pk, status_id=status.pk)


class Migration(migrations.Migration):
    dependencies = [
        ("core", "0001_initial"),
        ("materials", "0003_materialtype_unit_remove_material_material_type_and_more"),
    ]

    operations = [
        migrations.AddField(
            model_name="material",
            name="material_type",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT,
                                    to="materials.materialtype", verbose_name="Material type"),
        ),
        migrations.AddField(
            model_name="material",
            name="status",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT,
                                    to="core.status", verbose_name="Status"),
        ),
        migrations.AddField(
            model_name="material",
            name="unit",
            field=models.ForeignKey(null=True, on_delete=django.db.models.deletion.PROTECT,
                                    to="materials.unit", verbose_name="Unit measure"),
        ),
        migrations.RunPython(populate_material_references, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="material",
            name="material_type",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,
                                    to="materials.materialtype", verbose_name="Material type"),
        ),
        migrations.AlterField(
            model_name="material",
            name="status",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,
                                    to="core.status", verbose_name="Status"),
        ),
        migrations.AlterField(
            model_name="material",
            name="unit",
            field=models.ForeignKey(on_delete=django.db.models.deletion.PROTECT,
                                    to="materials.unit", verbose_name="Unit measure"),
        ),
    ]
