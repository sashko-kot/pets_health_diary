from django.contrib import admin
from django.urls import include, path


urlpatterns = [
    path("users/", include("users.urls")),
    path("admin/", admin.site.urls),
    path("", include("homepage.urls")),
    path("pets/", include("pets.urls")),
    path("records/", include("records.urls")),
]

handler404 = "homepage.views.page_not_found"
