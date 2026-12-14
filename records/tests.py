from datetime import timedelta
from types import SimpleNamespace

from django import forms
from django.test import SimpleTestCase
from django.utils import timezone

from records.forms import HealthRecordForm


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
