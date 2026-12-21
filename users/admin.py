from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django import forms
from django.utils.html import format_html_join
from django.urls import reverse
from owners.models import Owner
from pets.models import Pet
from records.models import HealthRecord
from .models import User

class OwnerChoiceFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["owner_id"] = forms.TypedChoiceField(
            label="Владелец", coerce=int, empty_value=None, required=False,
            choices=[("", "---------")] + list(Owner.objects.order_by("name").values_list("pk", "name")),
        )
        self.fields["owner_id"].initial = self.instance.owner_id

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Дневник питомцев", {"fields": ("display_name", "owner_id", "owner_pets", "owner_records")}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Дневник питомцев", {"fields": ("display_name", "owner_id")}),
    )
    readonly_fields = ("owner_pets", "owner_records")
    list_display = UserAdmin.list_display + ("display_name", "owner_name")

    def get_form(self, request, obj=None, **kwargs):
        base = super().get_form(request, obj, **kwargs)
        return type("OwnerChoiceForm", (OwnerChoiceFormMixin, base), {})

    @admin.display(description="Владелец")
    def owner_name(self, obj):
        return Owner.objects.filter(pk=obj.owner_id).values_list("name", flat=True).first() or "—"

    @admin.display(description="Питомцы владельца")
    def owner_pets(self, obj):
        if not obj.owner_id:
            return "—"
        return format_html_join(
            " | ", '<a href="{}">{}</a>',
            ((reverse("admin:pets_pet_change", args=[pet.pk]), pet.name)
             for pet in Pet.objects.filter(owner_id=obj.owner_id))
        ) or "—"

    @admin.display(description="Записи о здоровье")
    def owner_records(self, obj):
        if not obj.owner_id:
            return "—"
        return format_html_join(
            " | ", '<a href="{}">{} — {}</a>',
            ((reverse("admin:records_healthrecord_change", args=[record.pk]), record.pet.name, record.recorded_on)
             for record in HealthRecord.objects.filter(pet__owner_id=obj.owner_id).select_related("pet"))
        ) or "—"
