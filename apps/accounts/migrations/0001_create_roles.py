from django.db import migrations

ROLE_NAMES = ("manager", "sales", "admin")


def create_roles(apps, schema_editor) -> None:
    group_model = apps.get_model("auth", "Group")
    for role_name in ROLE_NAMES:
        group_model.objects.get_or_create(name=role_name)


def delete_roles(apps, schema_editor) -> None:
    group_model = apps.get_model("auth", "Group")
    group_model.objects.filter(name__in=ROLE_NAMES).delete()


class Migration(migrations.Migration):
    dependencies = [
        ("auth", "0012_alter_user_first_name_max_length"),
    ]

    operations = [
        migrations.RunPython(create_roles, delete_roles),
    ]
