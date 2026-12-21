"""Repair legacy SQLite auth migration history without deleting diary data."""
import os
import sqlite3
from datetime import datetime
from pathlib import Path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
import django
django.setup()
from django.db import connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.contrib.auth import get_user_model

path = Path(connection.settings_dict["NAME"])
backup = path.with_name(path.name + "." + datetime.now().strftime("%Y%m%d-%H%M%S") + ".bak")
with sqlite3.connect(path) as source, sqlite3.connect(backup) as target:
    source.backup(target)
print("Backup:", backup)
executor = MigrationExecutor(connection)
executor.migrate([("users", "0001_initial")])
User = get_user_model()
with transaction.atomic():
    if "auth_user" in connection.introspection.table_names():
        with connection.cursor() as cursor:
            cursor.execute("SELECT id, username, password, first_name, last_name, email, is_staff, is_active, is_superuser, date_joined, last_login FROM auth_user")
            rows = cursor.fetchall()
        for row in rows:
            keys = ("id", "username", "password", "first_name", "last_name", "email", "is_staff", "is_active", "is_superuser", "date_joined", "last_login")
            data = dict(zip(keys, row))
            username = data.pop("username")
            if not User.objects.filter(username=username).exists():
                if User.objects.filter(pk=data["id"]).exists():
                    data.pop("id")
                User.objects.create(username=username, **data)
    from owners.models import Owner
    for owner in Owner.objects.all():
        if User.objects.filter(owner_id=owner.pk).exists():
            continue
        username = "owner_" + str(owner.pk)
        while User.objects.filter(username=username).exists():
            username += "_"
        User.objects.create(username=username, display_name=owner.name, email=owner.email, owner_id=owner.pk, password="!")
print("Users:", User.objects.count())
print("Run python manage.py migrate next.")
