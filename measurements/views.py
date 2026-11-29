from datetime import date

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import MeasurementFilterForm, MeasurementForm
from .models import Measurement

SORT_FIELDS = {
    "date": "-value_date", "oldest": "value_date",
    "user": "user__name", "parameter": "parameter__name", "amount": "amount",
}


def measurements(request):
    form = MeasurementFilterForm(request.GET)
    values = Measurement.objects.with_details()
    if form.is_valid():
        data = form.cleaned_data
        if data["status"] == "":
            values = values.active()
        elif data["status"] != "all":
            values = values.filter(status=data["status"])
        if data["q"]:
            values = values.filter(Q(user__name__icontains=data["q"])
                                   | Q(parameter__name__icontains=data["q"]))
        if data["date"]:
            values = values.for_date(data["date"])
        for key in ("user", "parameter"):
            if data[key]:
                values = values.filter(**{key: data[key]})
        sort = data["sort"] or "date"
    else:
        values = values.none()
        sort = "date"
    page = Paginator(values.order_by(SORT_FIELDS[sort], "id"), 5).get_page(
        request.GET.get("page"))
    return render(request, "measurements/list.html", {
        "values": page.object_list, "page_obj": page, "form": form,
    })


def measurement_detail(request, value_id):
    value = get_object_or_404(
        Measurement.objects.with_details(), pk=value_id)
    return render(request, "measurements/detail.html", {"value": value})


def measurements_by_date(request):
    selected_date = request.GET.get("date", "").strip()
    found = None
    error = ""
    if selected_date:
        try:
            found = Measurement.objects.active().with_details().filter(
                    value_date=date.fromisoformat(selected_date))
        except ValueError:
            error = "Укажите корректную дату в формате ГГГГ-ММ-ДД."
            found = Measurement.objects.none()
    dates = Measurement.objects.active().values("value_date").annotate(
        total=Count("id")).order_by("value_date")
    return render(request, "measurements/by_date.html", {
        "date": selected_date, "values": found, "dates": dates, "error": error,
    })


@require_http_methods(["GET", "POST"])
def measurement_create(request):
    form = MeasurementForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                value = form.save()
        except IntegrityError:
            form.add_error(None, "Мерка на эту дату уже существует.")
        else:
            messages.success(request, "Мерка добавлена.")
            return redirect(value)
    return render(request, "measurements/form.html", {
        "form": form, "title": "Добавить мерку",
    })


@require_http_methods(["GET", "POST"])
def measurement_edit(request, value_id):
    value = get_object_or_404(Measurement, pk=value_id)
    form = MeasurementForm(
        request.POST if request.method == "POST" else None, instance=value)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                form.save()
        except IntegrityError:
            form.add_error(None, "Мерка на эту дату уже существует.")
        else:
            messages.success(request, "Изменения сохранены.")
            return redirect(value)
    return render(request, "measurements/form.html", {
        "form": form, "title": "Редактировать мерку", "value": value,
    })


@require_http_methods(["GET", "POST"])
def measurement_cancel(request, value_id):
    value = get_object_or_404(Measurement, pk=value_id)
    if request.method == "POST":
        value.status = Measurement.Status.CANCELLED
        value.save(update_fields=["status"])
        messages.success(request, "Мерка отменена и сохранена в истории.")
        return redirect(value)
    return render(request, "measurements/cancel.html", {"value": value})
