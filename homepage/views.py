from django.shortcuts import render
from django.views.generic import TemplateView

from db.database import get_connection, load_queries
from config.utils import DataMixin


class IndexView(DataMixin, TemplateView):
    template_name = "homepage/index.html"
    title_page = "Главная"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        query = load_queries()["total_counts"]
        with get_connection() as connection:
            counts = connection.execute(query).fetchone()
        context.update({
            "pet_count": counts["pet_count"],
            "record_count": counts["record_count"],
        })
        return context


def page_not_found(request, exception):
    return render(
        request,
        "homepage/404.html",
        status=404,
    )
