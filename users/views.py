from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView
from .forms import RegisterForm, ProfileForm

class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "users/form.html"
    success_url = reverse_lazy("users:registered")

class ProfileView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    template_name = "users/form.html"
    success_url = reverse_lazy("users:profile")
    def get_object(self, queryset=None):
        return self.request.user
