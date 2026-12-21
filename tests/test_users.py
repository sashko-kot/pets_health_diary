from django.urls import reverse
from users.forms import RegisterForm

def test_password(user):
    assert user.password != "StrongTest!123"
    assert user.check_password("StrongTest!123")

def test_registration_form(user):
    data = dict(username="newuser", email="new@example.test", password1="Unique!Password123", password2="Unique!Password123")
    assert RegisterForm(data).is_valid()
    data["username"] = user.username
    assert not RegisterForm(data).is_valid()

def test_login(client, user):
    response = client.post(reverse("users:login"), dict(username=user.username,password="StrongTest!123"))
    assert response.status_code == 302
    assert str(user.pk) == client.session["_auth_user_id"]

def test_profile(auth_client, user):
    response = auth_client.post(reverse("users:profile"), dict(display_name="New name",email="new@example.test",username="changed"))
    assert response.status_code == 302
    user.refresh_from_db()
    assert user.display_name == "New name"
    assert user.email == "new@example.test"
    assert user.username == "alice"
