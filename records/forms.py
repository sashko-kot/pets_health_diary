from django import forms
from django.utils import timezone

from records.models import HealthRecord


class HealthRecordForm(forms.ModelForm):
    class Meta:
        model = HealthRecord
        fields = [
            "pet",
            "recorded_on",
            "activity",
            "appetite",
            "symptoms",
            "weight_kg",
        ]
        labels = {
            "pet": "Питомец",
            "recorded_on": "Дата осмотра",
            "activity": "Активность",
            "appetite": "Аппетит",
            "symptoms": "Симптомы",
            "weight_kg": "Вес на осмотре, кг",
        }
        help_texts = {
            "pet": "Выберите питомца, к которому относится наблюдение.",
            "recorded_on": (
                "Укажите дату осмотра. Для питомца может быть только одна "
                "запись за день."
            ),
            "weight_kg": (
                "Вес проверяется относительно рекомендуемого веса питомца."
            ),
        }
        widgets = {
            "pet": forms.Select(attrs={"class": "form-select"}),
            "recorded_on": forms.DateInput(
                attrs={"class": "form-control", "type": "date"}
            ),
            "activity": forms.TextInput(attrs={"class": "form-control"}),
            "appetite": forms.TextInput(attrs={"class": "form-control"}),
            "symptoms": forms.Textarea(
                attrs={"class": "form-control", "rows": 4}
            ),
            "weight_kg": forms.NumberInput(
                attrs={"class": "form-control", "step": "0.01", "min": "0"}
            ),
        }

    def clean_recorded_on(self):
        recorded_on = self.cleaned_data.get("recorded_on")
        if recorded_on is None:
            raise forms.ValidationError("Укажите дату осмотра.")
        if recorded_on > timezone.localdate():
            raise forms.ValidationError(
                "Дата осмотра не может быть в будущем."
            )
        return recorded_on

    def clean_activity(self):
        value = (self.cleaned_data.get("activity") or "").strip()
        if not value:
            raise forms.ValidationError("Укажите активность питомца.")
        return value

    def clean_appetite(self):
        value = (self.cleaned_data.get("appetite") or "").strip()
        if not value:
            raise forms.ValidationError("Укажите состояние аппетита.")
        return value

    def clean_weight_kg(self):
        value = self.cleaned_data.get("weight_kg")
        if value is not None and value < 0:
            raise forms.ValidationError("Вес не может быть отрицательным.")
        return value

    def clean(self):
        cleaned_data = super().clean()
        pet = cleaned_data.get("pet")
        recorded_on = cleaned_data.get("recorded_on")
        weight = cleaned_data.get("weight_kg")
        same_existing_pet_day = (
            self.instance.pk is not None
            and pet is not None
            and recorded_on == self.instance.recorded_on
            and pet.pk == self.instance.pet_id
        )
        if (
            pet is not None
            and recorded_on is not None
            and not same_existing_pet_day
        ):
            records_for_day = HealthRecord.objects.filter(
                pet=pet,
                recorded_on=recorded_on,
            )
            if self.instance.pk is not None:
                records_for_day = records_for_day.exclude(
                    pk=self.instance.pk
                )
            if records_for_day.exists():
                self.add_error(
                    "recorded_on",
                    forms.ValidationError(
                        "Для этого питомца на выбранную дату запись уже "
                        "существует."
                    ),
                )
        if (
            pet is not None
            and weight is not None
            and weight > pet.recommended_weight_kg * 1.5
        ):
            raise forms.ValidationError(
                "Вес записи превышает рекомендуемый вес питомца более чем "
                "в 1,5 раза. Проверьте введённые данные."
            )
        return cleaned_data
