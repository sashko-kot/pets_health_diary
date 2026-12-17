import sqlite3
from datetime import timedelta
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import MagicMock, Mock, patch

from django import forms
from django.test import SimpleTestCase
from django.urls import reverse
from django.utils import timezone

from records.forms import HealthRecordForm
from records.models import HealthRecord


class HealthRecordFormTests(SimpleTestCase):
    def test_future_date_is_reported_as_a_field_error(self):
        future_date = timezone.localdate() + timedelta(days=1)
        form = HealthRecordForm(data={"recorded_on": future_date.isoformat()})

        self.assertFalse(form.is_valid())
        self.assertIn("recorded_on", form.errors)
        self.assertIn(
            "не может быть в будущем",
            str(form.errors["recorded_on"]),
        )

    def test_excessive_weight_is_reported_as_a_form_error(self):
        form = HealthRecordForm()
        form.cleaned_data = {
            "pet": SimpleNamespace(recommended_weight_kg=0.1),
            "weight_kg": 0.16,
        }

        with self.assertRaises(forms.ValidationError) as error:
            form.clean()

        self.assertIn("1,5 раза", str(error.exception))

    def test_record_form_has_field_hints(self):
        form = HealthRecordForm()

        self.assertTrue(form.fields["pet"].help_text)
        self.assertTrue(form.fields["recorded_on"].help_text)
        self.assertTrue(form.fields["weight_kg"].help_text)

    def test_existing_pet_day_record_is_rejected(self):
        recorded_on = timezone.localdate() - timedelta(days=1)
        pet = SimpleNamespace(pk=7, recommended_weight_kg=0.1)
        form = HealthRecordForm(data={
            "pet": "7",
            "recorded_on": recorded_on.isoformat(),
            "activity": "Обычная",
            "appetite": "Хороший",
            "symptoms": "Нет",
            "weight_kg": "0.1",
        })
        existing_records = MagicMock()
        existing_records.exists.return_value = True

        with (
            patch.object(
                form.fields["pet"],
                "to_python",
                return_value=pet,
            ),
            patch.object(form, "_post_clean"),
            patch.object(
                HealthRecord.objects,
                "filter",
                return_value=existing_records,
            ),
        ):
            is_valid = form.is_valid()

        self.assertFalse(is_valid)
        self.assertIn("recorded_on", form.errors)
        self.assertIn("уже существует", str(form.errors["recorded_on"]))


class HealthRecordSchemaTests(SimpleTestCase):
    def test_schema_blocks_duplicate_pet_and_date(self):
        connection = sqlite3.connect(":memory:")
        schema_path = (
            Path(__file__).resolve().parents[1] / "sql" / "schema.sql"
        )
        try:
            connection.executescript(
                schema_path.read_text(encoding="utf-8")
            )
            connection.execute(
                """
                INSERT INTO owners (id, name, email)
                VALUES (1, 'Owner', 'owner@example.test')
                """
            )
            connection.execute(
                """
                INSERT INTO pets (
                    id, name, species, owner_id, weight_kg,
                    recommended_weight_kg
                ) VALUES (1, 'Pet', 'Species', 1, 1, 1)
                """
            )
            connection.execute(
                """
                INSERT INTO health_records (
                    id, pet_id, recorded_on, activity, appetite, symptoms,
                    weight_kg
                ) VALUES (1, 1, '2026-01-01', 'Normal', 'Good', 'None', 1)
                """
            )

            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    """
                    INSERT INTO health_records (
                        id, pet_id, recorded_on, activity, appetite, symptoms,
                        weight_kg
                    ) VALUES (
                        2, 1, '2026-01-01', 'Normal', 'Good', 'None', 1
                    )
                    """
                )
        finally:
            connection.close()


class RecordDeleteViewTests(SimpleTestCase):
    def test_get_request_does_not_delete_record(self):
        response = self.client.get(
            reverse("records:record_delete", args=[42])
        )

        self.assertEqual(response.status_code, 405)

    @patch("records.views.get_object_or_404")
    def test_post_deletes_record_and_returns_to_list(self, get_object):
        record = Mock()
        get_object.return_value = record

        response = self.client.post(
            reverse("records:record_delete", args=[42])
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.url, reverse("records:records_list"))
        record.delete.assert_called_once_with()

    def test_record_detail_shows_delete_button_and_csrf_token(self):
        response = self.client.get(reverse("records:record_detail", args=[1]))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Удалить запись")
        self.assertContains(
            response,
            reverse("records:record_delete", args=[1]),
        )
        self.assertContains(response, 'name="csrfmiddlewaretoken"')
