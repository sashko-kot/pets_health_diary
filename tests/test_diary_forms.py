from datetime import timedelta
import pytest
from django.utils import timezone
from records.forms import HealthRecordForm

def data(pet, day):
    return dict(pet=pet.pk, recorded_on=day, activity="Normal", appetite="Good", symptoms="None", weight_kg=.1)

def test_future(pet):
    form = HealthRecordForm(data(pet, timezone.localdate()+timedelta(days=1)))
    assert not form.is_valid()
    assert "recorded_on" in form.errors

def test_duplicate(record, pet):
    form = HealthRecordForm(data(pet, record.recorded_on))
    assert not form.is_valid()
    assert "recorded_on" in form.errors

def test_edit_same_day(record, pet):
    assert HealthRecordForm(data(pet, record.recorded_on), instance=record).is_valid()

def test_new_day(record, pet):
    assert HealthRecordForm(data(pet, timezone.localdate())).is_valid()

@pytest.mark.parametrize("weight,valid", [(0.1,True),(-1,False),(0.2,False)])
def test_weight(pet, weight, valid):
    values = data(pet, timezone.localdate())
    values["weight_kg"] = weight
    assert HealthRecordForm(values).is_valid() == valid
