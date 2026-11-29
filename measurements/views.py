from datetime import date

from django.core.paginator import Paginator
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, render

from homepage.models import User
from parameters.models import Parameter
from .models import Measurement

SORT_FIELDS = {
    "date": "-value_date", "oldest": "value_date",
    "user": "user__name", "parameter": "parameter__name", "amount": "amount",
}


def measurements(request):
    values = Measurement.objects.select_related("user", "parameter")
    error = ""
    query = request.GET.get("q", "").strip()
    if query:
        values = values.filter(Q(user__name__icontains=query)
                               | Q(parameter__name__icontains=query))
    for key in ("user", "parameter"):
        value = request.GET.get(key, "")
        if value:
            if value.isascii() and value.isdigit() and len(value) < 10:
                values = values.filter(**{f"{key}_id": int(value)})
            else:
                error = "Некорректный идентификатор фильтра."
                values = values.none()
    selected_date = request.GET.get("date", "")
    if selected_date:
        try:
            values = values.filter(
                value_date=date.fromisoformat(selected_date))
        except ValueError:
            error = "Укажите дату в формате ГГГГ-ММ-ДД."
            values = values.none()
    sort = request.GET.get("sort", "date")
    if sort not in SORT_FIELDS:
        error = "Неизвестный способ сортировки."
        values = values.none()
    values = values.order_by(SORT_FIELDS.get(sort, "-value_date"), "id")
    page = Paginator(values, 5).get_page(request.GET.get("page"))
    return render(request, "measurements/list.html", {
        "values": page.object_list, "page_obj": page, "error": error,
        "users": User.objects.all(), "parameters": Parameter.objects.all(),
    })


def measurement_detail(request, value_id):
    value = get_object_or_404(
        Measurement.objects.select_related("user", "parameter"), pk=value_id)
    return render(request, "measurements/detail.html", {"value": value})


def measurements_by_date(request):
    selected_date = request.GET.get("date", "").strip()
    found = None
    error = ""
    if selected_date:
        try:
            found = Measurement.objects.select_related(
                "user", "parameter").filter(
                    value_date=date.fromisoformat(selected_date))
        except ValueError:
            error = "Укажите корректную дату в формате ГГГГ-ММ-ДД."
            found = Measurement.objects.none()
    dates = Measurement.objects.values("value_date").annotate(
        total=Count("id")).order_by("value_date")
    return render(request, "measurements/by_date.html", {
        "date": selected_date, "values": found, "dates": dates, "error": error,
    })
