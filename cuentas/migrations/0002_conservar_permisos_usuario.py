from django.db import migrations


def conservar_permisos(apps, schema_editor):
    content_types = apps.get_model("contenttypes", "ContentType").objects.using(
        schema_editor.connection.alias
    )
    if not content_types.filter(app_label="cuentas", model="user").exists():
        content_types.filter(app_label="auth", model="user").update(app_label="cuentas")


class Migration(migrations.Migration):
    dependencies = [("cuentas", "0001_initial")]

    operations = [migrations.RunPython(conservar_permisos, migrations.RunPython.noop)]
