from datetime import timedelta
from unittest.mock import patch

from django.test import SimpleTestCase
from django.utils import timezone

from pets.models import Pet
from records.forms import HealthRecordForm


class HealthRecordFormTests(SimpleTestCase):
    def setUp(self):
        self.pet = Pet(
            id=1,
            name="Шуша",
            species="Морская свинка",
            owner_id=1,
            weight_kg=0.85,
            recommended_weight_kg=0.9,
        )

    def make_form(self, recorded_on, weight):
        form = HealthRecordForm(data={
            "pet": str(self.pet.pk),
            "recorded_on": recorded_on.isoformat(),
            "activity": "Обычная",
            "appetite": "Хороший",
            "symptoms": "Нет",
            "weight_kg": str(weight),
        })
        with (
            patch.object(
                form.fields["pet"],
                "to_python",
                return_value=self.pet,
            ),
            patch.object(form, "_post_clean"),
        ):
            is_valid = form.is_valid()
        return form, is_valid

    def test_future_date_is_reported_as_a_field_error(self):
        form, is_valid = self.make_form(
            timezone.localdate() + timedelta(days=1),
            0.85,
        )

        self.assertFalse(is_valid)
        self.assertIn("recorded_on", form.errors)
        self.assertFalse(form.non_field_errors())

    def test_unusually_high_weight_is_reported_as_a_form_error(self):
        form, is_valid = self.make_form(
            timezone.localdate() - timedelta(days=1),
            1.36,
        )

        self.assertFalse(is_valid)
        self.assertNotIn("weight_kg", form.errors)
        self.assertTrue(form.non_field_errors())
