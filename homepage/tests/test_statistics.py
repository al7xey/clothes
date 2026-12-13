import pytest
from django.test import Client
from django.urls import reverse
from measurements.models import Measurement

pytestmark = pytest.mark.django_db


def test_statistics_is_personal(client, owner, foreign_measurement):
    response = client.get(reverse("homepage:statistics"))
    context = response.context
    assert context["measurements_total"] == owner.measurements.count()
    assert context["items_total"] == owner.items.count()
    assert foreign_measurement.pk not in [v["id"] for v in context["recent"]]
    assert len(context["per_parameter"]) == 4
    assert context["summary"]["total"] == 280.5
    assert all(u.pk == owner.pk for u in context["items_per_user"])


def test_new_user_has_empty_statistics(client, django_user_model):
    user = django_user_model.objects.create_user(
        username="empty", name="Без мерок", email="empty@ex.org"
    )
    client.force_login(user)
    response = client.get(reverse("homepage:statistics"))
    assert response.context["measurements_total"] == 0
    assert all(p.total == 0 for p in response.context["per_parameter"])
    assert not list(response.context["recent"])


def test_cancelled_amount_is_not_in_personal_summary(client, owner):
    Measurement.objects.create(
        user=owner,
        parameter_id=1,
        amount=98,
        value_date="2026-06-01",
        status="CANCELLED",
    )
    assert (
        client.get(reverse("homepage:statistics")).context["summary"]["total"]
        == 280.5
    )


def test_public_pages_and_protected_statistics():
    guest = Client()
    for name in ("homepage:index", "parameters:list"):
        assert guest.get(reverse(name)).status_code == 200
    assert guest.get(reverse("homepage:statistics")).status_code == 302
