from django.contrib import admin
from .models import HealthRecord

@admin.register(HealthRecord)
class HealthRecordAdmin(admin.ModelAdmin):
    list_display = ("id", "pet", "recorded_on", "activity", "appetite", "symptoms", "weight_kg")
    list_filter = ("recorded_on", "pet", "activity", "appetite")
    search_fields = ("pet__name", "symptoms", "activity", "appetite")
    list_select_related = ("pet",)
    date_hierarchy = "recorded_on"
    ordering = ("-recorded_on", "-id")
