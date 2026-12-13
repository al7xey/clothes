from datetime import date, timedelta

import pytest
from django.test import Client
from django.urls import reverse
from measurements.models import Measurement

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize(
    "query",
    [
        {},
        {"user": 2},
        {"q": "Обхват"},
        {"status": "all"},
        {"sort": "amount"},
        {"date": "2026-09-15"},
    ],
)
def test_list_never_contains_foreign_records(
    authenticated_client, owner, foreign_measurement, query
):
    response = authenticated_client.get(reverse("measurements:list"), query)
    assert response.status_code == 200
    assert all(v.user_id == owner.pk for v in response.context["values"])
    assert foreign_measurement not in response.context["values"]


def test_second_user_sees_own_records(client, other_user, foreign_measurement):
    client.force_login(other_user)
    values = client.get(reverse("measurements:list")).context["values"]
    assert list(values) == [foreign_measurement]


def test_pagination_preserves_filter(client, owner):
    for i in range(8):
        Measurement.objects.create(
            user=owner,
            parameter_id=1,
            amount=98,
            value_date=date(2026, 5, 1) + timedelta(days=i),
        )
    response = client.get(
        reverse("measurements:list"),
        {"sort": "oldest", "parameter": 1, "page": 2},
    )
    assert response.context["page_obj"].number == 2
    assert (
        "sort=oldest&amp;parameter=1&amp;page=1" in response.content.decode()
    )
    assert all(v.user_id == owner.pk for v in response.context["values"])


@pytest.mark.parametrize(
    "url",
    [
        "/measurements/create/",
        "/measurements/1/edit/",
        "/measurements/1/cancel/",
    ],
)
def test_guest_cannot_mutate(url, own_measurement):
    before = Measurement.objects.count()
    response = Client().post(url, {"amount": 77})
    assert response.status_code == 302
    own_measurement.refresh_from_db()
    assert own_measurement.status == "ACTIVE"
    assert own_measurement.amount == 98.5
    assert Measurement.objects.count() == before
