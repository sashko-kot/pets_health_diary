from django.urls import path, reverse_lazy
from django.contrib.auth import views as auth
from django.views.generic import TemplateView
from .views import RegisterView, ProfileView
app_name = "users"
urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("registered/", TemplateView.as_view(template_name="users/registered.html"), name="registered"),
    path("profile/", ProfileView.as_view(), name="profile"),
    path("login/", auth.LoginView.as_view(template_name="users/form.html"), name="login"),
    path("logout/", auth.LogoutView.as_view(), name="logout"),
    path("password/change/", auth.PasswordChangeView.as_view(template_name="users/form.html", success_url=reverse_lazy("users:profile")), name="password_change"),
    path("password/reset/", auth.PasswordResetView.as_view(template_name="users/form.html", email_template_name="users/reset_email.txt", success_url=reverse_lazy("users:password_reset_done")), name="password_reset"),
    path("password/reset/done/", TemplateView.as_view(template_name="users/reset_done.html"), name="password_reset_done"),
    path("password/reset/<uidb64>/<token>/", auth.PasswordResetConfirmView.as_view(template_name="users/form.html", success_url=reverse_lazy("users:login")), name="password_reset_confirm"),
]
