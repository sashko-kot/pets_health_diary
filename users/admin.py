from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("Diary", {
            "fields": ("display_name", "owner_id")
            }),
        )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ("Diary", {
            "fields": ("display_name", "email", "owner_id")
            }),
    )
