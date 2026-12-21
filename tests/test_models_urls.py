import pytest
from django.urls import reverse
from records.models import HealthRecord

def test_relationship(record, pet):
    assert record.pet_id == pet.pk
    assert pet.health_records.filter(pk=record.pk).exists()
    assert record.weight_kg == .1

@pytest.mark.parametrize("route,args,expected", [
    ("records_list", [], "/records/"),
    ("record_detail", [1], "/records/1/"),
    ("record_edit", [1], "/records/1/edit/"),
])
def test_urls(route,args,expected):
    assert reverse("records:"+route,args=args) == expected
