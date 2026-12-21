from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.exceptions import PermissionDenied
from datetime import date

from django.http import Http404
from django.urls import reverse
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from config.utils import DataMixin
from db.database import get_connection, load_queries
from models.owners import Owner
from models.pets import Pet, format_weight
from models.records import HealthRecord
from pets.models import Pet as DjangoPet

from .forms import PetForm


class PetsListView(LoginRequiredMixin, DataMixin, ListView):
    template_name = "pets/pets_list.html"
    context_object_name = "pets"
    title_page = "Питомцы"
    allow_empty = True

    def get_queryset(self):
        queries = load_queries()
        self.species = self.request.GET.get("species", "").strip()
        query = (
            queries["pets_by_species"]
            if self.species
            else queries["list_pets"]
        )
        params = (f"%{self.species}%",) if self.species else ()
        with get_connection() as connection:
            rows = connection.execute(query, params).fetchall()

        pets = []
        for row in rows:
            if row['owner_id'] != self.request.user.owner_id:
                continue
            pet = Pet(
                id=row["id"],
                name=row["name"],
                species=row["species"],
                owner_id=row["owner_id"],
                weight_kg=row["weight_kg"],
                recommended_weight_kg=row["recommended_weight_kg"],
            )
            pets.append({
                "pet": pet,
                "owner": Owner(
                    row["owner_id"], row["owner_name"], row["owner_email"]
                ),
                "weight_display": format_weight(pet.weight_kg),
            })
        self.total_count = len(pets)
        return pets

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["species"] = self.species
        context["total_count"] = self.total_count
        return context


class PetDetailView(LoginRequiredMixin, DataMixin, DetailView):
    template_name = "pets/pet_detail.html"
    context_object_name = "pet"
    pk_url_kwarg = "pet_id"
    title_page = "Карточка питомца"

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
        queries = load_queries()
        pet_id = self.kwargs[self.pk_url_kwarg]
        with get_connection() as connection:
            row = connection.execute(
                queries["pet_detail"], (pet_id,)
            ).fetchone()
            record_rows = (
                connection.execute(
                    queries["pet_records"], (pet_id,)
                ).fetchall()
                if row else []
            )
        if row is None or row['owner_id'] != self.request.user.owner_id:
            raise Http404("Питомец не найден")

        pet = Pet(
            id=row["id"],
            name=row["name"],
            species=row["species"],
            owner_id=row["owner_id"],
            weight_kg=row["weight_kg"],
            recommended_weight_kg=row["recommended_weight_kg"],
        )
        records = []
        for record_row in record_rows:
            record = HealthRecord(
                id=record_row["id"],
                pet_id=record_row["pet_id"],
                recorded_on=date.fromisoformat(record_row["recorded_on"]),
                activity=record_row["activity"],
                appetite=record_row["appetite"],
                symptoms=record_row["symptoms"],
                weight_kg=record_row["weight_kg"],
            )
            records.append({
                "record": record,
                "weight_display": format_weight(record.weight_kg),
            })
        self.detail_context = {
            "owner": Owner(
                row["owner_id"], row["owner_name"], row["owner_email"]
            ),
            "weight_display": format_weight(pet.weight_kg),
            "records": records,
        }
        return pet

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        if self.object is None:
            return self.get_mixin_context(context, title="Питомец не найден")
        context.update(self.detail_context)
        return self.get_mixin_context(
            context,
            title=f"{self.object.name} | Питомец",
        )


class PetCreateView(LoginRequiredMixin, DataMixin, CreateView):
    def form_valid(self, form):
        if self.request.user.owner_id is None:
            raise PermissionDenied
        form.instance.owner_id = self.request.user.owner_id
        return super().form_valid(form)

    model = DjangoPet
    form_class = PetForm
    template_name = "pets/pet_form.html"
    title_page = "Добавить питомца"
    extra_context = {"is_edit": False}

    def get_success_url(self):
        return reverse("pets:pet_detail", kwargs={"pet_id": self.object.pk})


class PetUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    def get_queryset(self):
        return DjangoPet.objects.filter(owner_id=self.request.user.owner_id)

    model = DjangoPet
    form_class = PetForm
    template_name = "pets/pet_form.html"
    pk_url_kwarg = "pet_id"
    context_object_name = "pet"
    title_page = "Редактировать питомца"
    extra_context = {"is_edit": True}

    def get_success_url(self):
        return reverse("pets:pet_detail", kwargs={"pet_id": self.object.pk})
