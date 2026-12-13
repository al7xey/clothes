import pytest
from django.core.management import call_command
from django.db.models.deletion import ProtectedError

from homepage.models import User
from measurements.models import Measurement

pytestmark = pytest.mark.django_db


def test_import_can_be_repeated():
    before = Measurement.objects.count()
    call_command("import_pr7")
    assert Measurement.objects.count() == before
    assert Measurement.objects.get(pk=1).user.name == "Алексей Семенов"


def test_related_user_is_protected():
    with pytest.raises(ProtectedError):
        User.objects.get(pk=1).delete()


def test_filters_and_invalid_parameters(client):
    response = client.get("/measurements/?user=1&sort=amount")
    assert response.status_code == 200
    assert all(v.user_id == 1 for v in response.context["values"])
    for query in ("date=bad", "sort=sql", "parameter=" + "9" * 60):
        response = client.get("/measurements/?" + query)
        assert response.status_code == 200
        assert not list(response.context["values"])


def test_pagination_preserves_filters(client):
    from datetime import date, timedelta

    for i in range(7):
        Measurement.objects.create(
            user_id=1,
            parameter_id=1,
            amount=98,
            value_date=date(2026, 1, 1) + timedelta(i),
        )
    response = client.get("/measurements/?user=1&sort=oldest&page=2")
    page = response.context["page_obj"]
    assert page.number == 2
    assert all(v.user_id == 1 for v in page.object_list)
    assert "user=1&amp;sort=oldest&amp;page=1" in response.content.decode()


def test_missing_object_uses_custom_page(client, settings):
    settings.DEBUG = False
    response = client.get("/measurements/99999/")
    assert response.status_code == 404
    assert "На главную" in response.content.decode()
