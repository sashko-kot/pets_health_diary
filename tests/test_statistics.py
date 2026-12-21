from django.urls import reverse
from django.contrib.auth.models import Permission

def test_statistics(auth_client, user, record):
    user.user_permissions.add(Permission.objects.get(codename="manage_diary", content_type__app_label="users"))
    assert auth_client.get(reverse("records:statistics")).status_code == 200

def test_statistics_forbidden(auth_client):
    assert auth_client.get(reverse("records:statistics")).status_code == 403
