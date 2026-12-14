from django.urls import path

from .views import (
    PetCreateView,
    PetDetailView,
    PetUpdateView,
    PetsListView,
)


app_name = "pets"

urlpatterns = [
    path("", PetsListView.as_view(), name="pets_list"),
    path("create/", PetCreateView.as_view(), name="pet_create"),
    path("<int:pet_id>/edit/", PetUpdateView.as_view(), name="pet_edit"),
    path("<int:pet_id>/", PetDetailView.as_view(), name="pet_detail"),
]
