from django.contrib import admin
from .models import Owner
from pets.models import Pet

class PetInline(admin.TabularInline):
    model = Pet
    extra = 0

@admin.register(Owner)
class OwnerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "email")
    search_fields = ("name", "email")
    inlines = [PetInline]
