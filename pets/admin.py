from django.contrib import admin
from .models import Pet
from records.models import HealthRecord

class HealthRecordInline(admin.TabularInline):
    model = HealthRecord
    extra = 0

@admin.register(Pet)
class PetAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "species", "owner", "weight_kg", "recommended_weight_kg")
    list_filter = ("species", "owner")
    search_fields = ("name", "owner__name")
    list_select_related = ("owner",)
    inlines = [HealthRecordInline]
