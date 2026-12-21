from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, UpdateView
from django.db import transaction
from owners.models import Owner
from .forms import RegisterForm, ProfileForm

class RegisterView(CreateView):
    form_class = RegisterForm
    template_name = "users/form.html"
    success_url = reverse_lazy("users:registered")

    @transaction.atomic
    def form_valid(self, form):
        if Owner.objects.filter(email=form.cleaned_data['email']).exists():
            form.add_error('email', 'Этот адрес уже связан с владельцем. Обратитесь к администратору.')
            return self.form_invalid(form)
        owner = Owner.objects.create(name=form.cleaned_data.get('display_name') or form.cleaned_data['username'], email=form.cleaned_data['email'])
        form.instance.owner_id = owner.pk
        return super().form_valid(form)

class ProfileView(LoginRequiredMixin, UpdateView):
    form_class = ProfileForm
    template_name = "users/form.html"
    success_url = reverse_lazy("users:profile")
    def get_object(self, queryset=None):
        return self.request.user
