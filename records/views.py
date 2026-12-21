from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.decorators import login_required, permission_required
from datetime import date
from types import SimpleNamespace

from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView, UpdateView
from django.views.decorators.http import require_POST

from config.utils import DataMixin
from db.database import get_connection, load_queries
from models.owners import Owner
from models.pets import format_weight
from models.records import HealthRecord
from records.models import HealthRecord as DjangoHealthRecord

from .forms import HealthRecordForm


class RecordsListView(LoginRequiredMixin, DataMixin, ListView):
    template_name = "records/records_list.html"
    context_object_name = "records"
    title_page = "Записи"
    allow_empty = True

    def get_queryset(self):
        query = load_queries()["list_records"]
        with get_connection() as connection:
            rows = connection.execute(query).fetchall()
        records = [_record_context(row) for row in rows if row['owner_id'] == self.request.user.owner_id]
        self.total_count = len(records)
        return records

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["total_count"] = self.total_count
        return context


def _record_context(row):
    record = HealthRecord(
        id=row["id"],
        pet_id=row["pet_id"],
        recorded_on=date.fromisoformat(row["recorded_on"]),
        activity=row["activity"],
        appetite=row["appetite"],
        symptoms=row["symptoms"],
        weight_kg=row["weight_kg"],
    )
    pet = SimpleNamespace(
        id=record.pet_id,
        name=row["pet_name"],
        species=row["species"],
    )
    owner = Owner(row["owner_id"], row["owner_name"], row["owner_email"])
    return {
        "record": record,
        "pet": pet,
        "owner": owner,
        "weight_display": format_weight(record.weight_kg),
    }


class RecordDetailView(LoginRequiredMixin, DataMixin, DetailView):
    template_name = "records/record_detail.html"
    context_object_name = "record"
    pk_url_kwarg = "record_id"
    title_page = "Запись дневника"

    def get(self, request, *args, **kwargs):
        try:
            self.object = self.get_object()
        except Http404:
            self.object = None
            return self.render_to_response(
                self.get_context_data(),
                status=404,
            )
        return self.render_to_response(self.get_context_data())

    def get_object(self, queryset=None):
        query = load_queries()["record_detail"]
        record_id = self.kwargs[self.pk_url_kwarg]
        with get_connection() as connection:
            row = connection.execute(query, (record_id,)).fetchone()
        if row is None or row['owner_id'] != self.request.user.owner_id:
            raise Http404("Запись не найдена")
        self.detail_context = _record_context(row)
        return self.detail_context["record"]

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object is None:
            return self.get_mixin_context(context, title="Запись не найдена")
        context.update(self.detail_context)
        return self.get_mixin_context(
            context,
            title=(
                "Запись от "
                f"{self.object.recorded_on.strftime('%d.%m.%Y')}"
            ),
        )


@login_required
def records_search(request):
    symptom = request.GET.get("symptom", "").strip()
    date_from = request.GET.get("date_from", "").strip()
    date_to = request.GET.get("date_to", "").strip()
    rows = []
    if date_from and date_to:
        query = load_queries()["records_in_date_range"]
        with get_connection() as connection:
            rows = connection.execute(query, (date_from, date_to)).fetchall()
    elif symptom:
        query = load_queries()["records_by_symptom"]
        with get_connection() as connection:
            rows = connection.execute(query, (f"%{symptom}%",)).fetchall()
    return render(request, "records/records_search.html", {
        "records": [_record_context(row) for row in rows if row["owner_id"] == request.user.owner_id],
        "symptom": symptom,
        "date_from": date_from,
        "date_to": date_to,
    })


@login_required
@permission_required('users.manage_diary', raise_exception=True)
def statistics(request):
    queries = load_queries()
    with get_connection() as connection:
        pet_stats = connection.execute(queries["pet_statistics"]).fetchall()
        symptom_stats = connection.execute(
            queries["symptom_statistics"], (1,)
        ).fetchall()
        owner_stats = connection.execute(
            queries["owner_pet_counts"]
        ).fetchall()
    return render(request, "records/statistics.html", {
        "pet_statistics": pet_stats,
        "symptom_statistics": symptom_stats,
        "owner_statistics": owner_stats,
    })


class RecordCreateView(LoginRequiredMixin, DataMixin, CreateView):
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["pet"].queryset = form.fields["pet"].queryset.filter(owner_id=self.request.user.owner_id)
        return form

    model = DjangoHealthRecord
    form_class = HealthRecordForm
    template_name = "records/record_form.html"
    title_page = "Добавить запись"
    extra_context = {"is_edit": False}

    def get_success_url(self):
        return reverse(
            "records:record_detail",
            kwargs={"record_id": self.object.pk},
        )


class RecordUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["pet"].queryset = form.fields["pet"].queryset.filter(owner_id=self.request.user.owner_id)
        return form
    def get_queryset(self):
        return DjangoHealthRecord.objects.filter(pet__owner_id=self.request.user.owner_id)

    model = DjangoHealthRecord
    form_class = HealthRecordForm
    template_name = "records/record_form.html"
    pk_url_kwarg = "record_id"
    context_object_name = "record"
    title_page = "Редактировать запись"
    extra_context = {"is_edit": True}

    def get_success_url(self):
        return reverse(
            "records:record_detail",
            kwargs={"record_id": self.object.pk},
        )


@login_required
@require_POST
def record_delete(request, record_id):
    record = get_object_or_404(DjangoHealthRecord, pk=record_id, pet__owner_id=request.user.owner_id)
    record.delete()
    return redirect("records:records_list")
