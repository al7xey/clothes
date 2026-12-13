from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from django.views.generic import TemplateView

from sizesystem.mixins import DataMixin

from django.db.models import Avg, Count, F, Max, Min, Q, Sum

from homepage.models import User
from items.models import Item
from measurements.models import Measurement
from parameters.models import Parameter


class HomeView(DataMixin, TemplateView):
    template_name = "homepage/index.html"
    title_page = "Главная — Учёт размеров одежды"


@login_required
def statistics(request):
    own = Q(measurements__user=request.user)
    per_parameter = Parameter.objects.annotate(
        total=Count("measurements", filter=own),
        average=Avg(
            "measurements__amount",
            filter=own & ~Q(measurements__status=Measurement.Status.CANCELLED),
        ),
    )
    items_per_user = User.objects.filter(pk=request.user.pk).annotate(
        total=Count("items")
    )
    active_users = (
        User.objects.filter(pk=request.user.pk)
        .annotate(total=Count("measurements"))
        .filter(total__gte=2)
        .order_by("-total", "name")
    )
    return render(
        request,
        "homepage/statistics.html",
        {
            "users_total": User.objects.filter(pk=request.user.pk).count(),
            "measurements_total": Measurement.objects.filter(
                user=request.user
            ).count(),
            "items_total": Item.objects.filter(user=request.user).count(),
            "per_parameter": per_parameter,
            "items_per_user": items_per_user,
            "active_users": active_users,
            "statuses": Measurement.objects.filter(user=request.user)
            .values("status")
            .annotate(total=Count("id"))
            .order_by("status"),
            "recent": Measurement.objects.active()
            .filter(user=request.user)
            .annotate(
                user_name=F("user__name"),
                parameter_name=F("parameter__name"),
            )
            .order_by("-value_date", "-id")
            .values("id", "user_name", "parameter_name", "amount")[:5],
            "summary": Measurement.objects.active()
            .filter(user=request.user)
            .aggregate(
                minimum=Min("amount"),
                maximum=Max("amount"),
                total=Sum("amount"),
            ),
        },
    )


def page_not_found(request, exception):
    """Собственная страница ошибки 404."""
    return render(request, "404.html", status=404)


def catch_all_404(request, unmatched_path):
    """Показывает собственную страницу для неизвестного маршрута."""
    return page_not_found(request, None)
