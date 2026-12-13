import pytest
from django.contrib.auth.models import Group
from homepage.models import User as AuthUser
from django.core.management import call_command
from django.db import connection
from django.test.utils import CaptureQueriesContext

from items.models import Item
from measurements.models import Measurement
from parameters.models import Parameter

pytestmark = pytest.mark.django_db


def test_admin_requires_login(client):
    assert client.get("/admin/").status_code == 302


def test_staff_group_can_view_but_cannot_add(client):
    call_command("setup_groups")
    staff = AuthUser.objects.create_user("observer", is_staff=True)
    staff.groups.add(Group.objects.get(name="Наблюдатели"))
    client.force_login(staff)
    assert client.get("/admin/measurements/measurement/").status_code == 200
    response = client.get("/admin/measurements/measurement/add/")
    assert response.status_code == 403


def test_admin_pages_and_inline(client):
    user = AuthUser.objects.create_superuser("admin", password="testing12345")
    client.force_login(user)
    for url in (
        "/admin/",
        "/admin/measurements/measurement/?q=Алексей",
        "/admin/homepage/user/1/change/",
        "/admin/items/item/1/change/",
    ):
        assert client.get(url).status_code == 200


def test_select_related_avoids_extra_queries():
    with CaptureQueriesContext(connection) as queries:
        rows = list(Measurement.objects.with_details())
        result = [(row.user.name, row.parameter.name) for row in rows]
    assert result
    assert len(queries) == 1


def test_cancelled_measurement_does_not_change_size():
    item = Item.objects.get(pk=1)
    expected = item.fit_status()
    Measurement.objects.create(
        user_id=1,
        parameter_id=1,
        amount=85,
        value_date="2026-11-01",
        status="CANCELLED",
    )
    assert item.fit_status() == expected
    assert not Measurement.objects.active().filter(status="CANCELLED").exists()


def test_slug_and_old_url_work(client):
    item = Item.objects.get(pk=1)
    assert item.slug == "kurtka-zimniaia-1" or item.slug.endswith("-1")
    assert item.slug.isascii()
    assert client.get(item.get_absolute_url()).status_code == 200
    assert client.get("/items/1/").status_code == 200


def test_generated_field_refreshes():
    parameter = Parameter.objects.get(pk=1)
    parameter.max_value += 10
    parameter.save()
    parameter.refresh_from_db()
    assert parameter.range_width == parameter.max_value - parameter.min_value
