from django.db import migrations

def import_owners(apps, schema_editor):
    User = apps.get_model("users", "User")
    alias = schema_editor.connection.alias
    if "owners" not in schema_editor.connection.introspection.table_names():
        return
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("SELECT id, name, email FROM owners")
        owners = cursor.fetchall()
    for owner_id, name, email in owners:
        users = User.objects.using(alias)
        if users.filter(owner_id=owner_id).exists():
            continue
        username = "owner_" + str(owner_id)
        while users.filter(username=username).exists():
            username += "_"
        users.create(username=username, display_name=name, email=email,
                     owner_id=owner_id, password="!", is_active=True,
                     is_staff=False, is_superuser=False)

class Migration(migrations.Migration):
    dependencies = [("users", "0001_initial")]
    operations = [migrations.RunPython(import_owners, migrations.RunPython.noop)]
