import pytest
from django.db import connection
from pathlib import Path
from owners.models import Owner
from pets.models import Pet
from records.models import HealthRecord
from django.utils import timezone
from datetime import timedelta

@pytest.fixture
def diary_db(transactional_db, monkeypatch):
    # Use the Django test connection for legacy SQL reads, never production data.
    from contextlib import contextmanager
    import sqlite3
    import db.database
    import pets.views
    import records.views
    import homepage.views
    connection.ensure_connection()
    raw = connection.connection
    raw.executescript((Path(__file__).parent / "sql/schema.sql").read_text())
    @contextmanager
    def test_connection():
        old = raw.row_factory
        raw.row_factory = sqlite3.Row
        try:
            yield raw
        finally:
            raw.row_factory = old
    for module in (db.database, pets.views, records.views, homepage.views):
        monkeypatch.setattr(module, "get_connection", test_connection)
    yield
    with connection.cursor() as cursor:
        for table in ("health_records", "pets", "owners"):
            cursor.execute("DELETE FROM " + table)

@pytest.fixture
def user(diary_db, django_user_model):
    owner = Owner.objects.create(name="Alice", email="alice@example.test")
    return django_user_model.objects.create_user(username="alice", password="StrongTest!123", owner_id=owner.pk)

@pytest.fixture
def other_user(diary_db, django_user_model):
    owner = Owner.objects.create(name="Bob", email="bob@example.test")
    return django_user_model.objects.create_user(username="bob", password="StrongTest!123", owner_id=owner.pk)

@pytest.fixture
def pet(user):
    return Pet.objects.create(name="Hamster", species="Hamster", owner_id=user.owner_id, weight_kg=.1, recommended_weight_kg=.1)

@pytest.fixture
def record(pet):
    return HealthRecord.objects.create(pet=pet, recorded_on=timezone.localdate()-timedelta(days=1), activity="Normal", appetite="Good", symptoms="None", weight_kg=.1)

@pytest.fixture
def other_record(other_user):
    pet = Pet.objects.create(name="Other", species="Hamster", owner_id=other_user.owner_id, weight_kg=.1, recommended_weight_kg=.1)
    return HealthRecord.objects.create(pet=pet, recorded_on=timezone.localdate(), activity="Normal", appetite="Good", symptoms="None", weight_kg=.1)

@pytest.fixture
def auth_client(client, user):
    client.force_login(user)
    return client
