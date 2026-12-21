import pytest
from django.urls import reverse
from records.models import HealthRecord

def test_list(auth_client, record, other_record):
    response = auth_client.get(reverse("records:records_list"))
    assert response.status_code == 200
    assert [item["record"].id for item in response.context["records"]] == [record.pk]

def test_second_user(client, other_user, other_record):
    client.force_login(other_user)
    assert client.get(reverse("records:record_detail", args=[other_record.pk])).status_code == 200

def test_detail(auth_client, record):
    response = auth_client.get(reverse("records:record_detail", args=[record.pk]))
    assert response.status_code == 200
    assert response.context["record"].id == record.pk

@pytest.mark.parametrize("route", ["record_detail", "record_edit"])
def test_foreign_object(auth_client, other_record, route):
    assert auth_client.get(reverse("records:"+route, args=[other_record.pk])).status_code == 404

def test_foreign_delete(auth_client, other_record):
    assert auth_client.post(reverse("records:record_delete", args=[other_record.pk])).status_code == 404
    assert HealthRecord.objects.filter(pk=other_record.pk).exists()

def test_delete_methods(auth_client, record):
    url = reverse("records:record_delete", args=[record.pk])
    assert auth_client.get(url).status_code == 405
    assert HealthRecord.objects.filter(pk=record.pk).exists()
    assert auth_client.post(url).status_code == 302
    assert not HealthRecord.objects.filter(pk=record.pk).exists()
    assert auth_client.post(url).status_code == 404

@pytest.mark.parametrize("route,args", [("records_list", []), ("record_detail", [1])])
def test_anonymous(client, route, args):
    response = client.get(reverse("records:"+route, args=args))
    assert response.status_code == 302
    assert reverse("users:login") in response.url

def test_missing(auth_client):
    assert auth_client.get(reverse("records:record_detail", args=[999999])).status_code == 404
