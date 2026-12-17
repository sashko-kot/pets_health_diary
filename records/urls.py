from django.urls import path

from .views import (
    RecordCreateView,
    RecordDetailView,
    RecordUpdateView,
    RecordsListView,
    record_delete,
    records_search,
    statistics,
)


app_name = "records"

urlpatterns = [
    path("", RecordsListView.as_view(), name="records_list"),
    path("create/", RecordCreateView.as_view(), name="record_create"),
    path("search/", records_search, name="records_search"),
    path("statistics/", statistics, name="statistics"),
    path(
        "<int:record_id>/edit/",
        RecordUpdateView.as_view(),
        name="record_edit",
    ),
    path("<int:record_id>/delete/", record_delete, name="record_delete"),
    path("<int:record_id>/", RecordDetailView.as_view(), name="record_detail"),
]
