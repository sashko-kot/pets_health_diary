from django.contrib.auth.models import AbstractUser
from django.db import models

class User(AbstractUser):
    display_name = models.CharField(max_length=150, blank=True)
    owner_id = models.IntegerField(null=True, blank=True, unique=True)

    class Meta:
        permissions = [("manage_diary", "Can manage diary")]
