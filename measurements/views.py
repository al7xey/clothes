from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required, permission_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db import IntegrityError, transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from django.views.generic import CreateView, DetailView, ListView, UpdateView

from sizesystem.mixins import DataMixin
from .forms import MeasurementFilterForm, MeasurementForm
from .models import Measurement

SORT_FIELDS = {
    "date": "-value_date",
    "oldest": "value_date",
    "parameter": "parameter__name",
    "amount": "amount",
}


class MeasurementListView(LoginRequiredMixin, DataMixin, ListView):
    model = Measurement
    template_name = "measurements/list.html"
    context_object_name = "values"
    title_page = "Мерки"
    allow_empty = True
    ordering = ("-value_date", "id")

    def get_queryset(self):
        self.form = MeasurementFilterForm(self.request.GET)
        values = Measurement.objects.with_details().filter(
            user=self.request.user
        )
        if not self.form.is_valid():
            return values.none()
        data = self.form.cleaned_data
        if data["status"] == "":
            values = values.active()
        elif data["status"] != "all":
            values = values.filter(status=data["status"])
        if data["q"]:
            values = values.filter(Q(parameter__name__icontains=data["q"]))
        if data["date"]:
            values = values.for_date(data["date"])
        for key in ("parameter",):
            if data[key]:
                values = values.filter(**{key: data[key]})
        return values.order_by(SORT_FIELDS[data["sort"] or "date"], "id")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context.update(
            form=self.form,
            active_count=(
                Measurement.objects.active()
                .filter(user=self.request.user)
                .count()
            ),
        )
        return context


class OwnerQuerysetMixin(LoginRequiredMixin):
    def get_queryset(self):
        return super().get_queryset().filter(user=self.request.user)


class MeasurementDetailView(OwnerQuerysetMixin, DataMixin, DetailView):
    queryset = Measurement.objects.with_details()
    template_name = "measurements/detail.html"
    context_object_name = "value"
    pk_url_kwarg = "value_id"
    title_page = "Карточка мерки"


class MeasurementSaveMixin(LoginRequiredMixin, DataMixin):
    model = Measurement
    form_class = MeasurementForm
    template_name = "measurements/form.html"
    pk_url_kwarg = "value_id"

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        instance = kwargs.get("instance") or Measurement()
        instance.user = self.request.user
        kwargs["instance"] = instance
        return kwargs

    def form_valid(self, form):
        try:
            with transaction.atomic():
                response = super().form_valid(form)
        except IntegrityError:
            form.add_error(None, "Мерка на эту дату уже существует.")
            return self.form_invalid(form)
        messages.success(self.request, "Мерка сохранена.")
        return response


class MeasurementCreateView(MeasurementSaveMixin, CreateView):
    title_page = "Добавить мерку"


class MeasurementUpdateView(
    OwnerQuerysetMixin, MeasurementSaveMixin, UpdateView
):
    title_page = "Редактировать мерку"


@login_required
def measurements_by_date(request):
    selected_date = request.GET.get("date", "").strip()
    found = None
    error = ""
    if selected_date:
        try:
            found = (
                Measurement.objects.active()
                .with_details()
                .filter(
                    user=request.user,
                    value_date=date.fromisoformat(selected_date),
                )
            )
        except ValueError:
            error = "Укажите корректную дату в формате ГГГГ-ММ-ДД."
            found = Measurement.objects.none()
    dates = (
        Measurement.objects.active()
        .filter(user=request.user)
        .values("value_date")
        .annotate(total=Count("id"))
        .order_by("value_date")
    )
    return render(
        request,
        "measurements/by_date.html",
        {
            "date": selected_date,
            "values": found,
            "dates": dates,
            "error": error,
        },
    )


@login_required
@require_POST
def measurement_cancel(request, value_id):
    value = get_object_or_404(Measurement, pk=value_id, user=request.user)
    value.status = Measurement.Status.CANCELLED
    value.save(update_fields=["status"])
    messages.success(request, "Мерка отменена и сохранена в истории.")
    return redirect(value)


@login_required
def cancel_confirm(request, value_id):
    value = get_object_or_404(Measurement, pk=value_id, user=request.user)
    return render(
        request,
        "measurements/cancel.html",
        {"value": value, "title": "Отменить мерку"},
    )


@login_required
@permission_required("measurements.review_measurement", raise_exception=True)
def review(request):
    return render(
        request,
        "measurements/review.html",
        {
            "values": Measurement.objects.with_details(),
        },
    )
