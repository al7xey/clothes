import io
from datetime import timedelta
from unittest.mock import patch

import pytest
from PIL import Image
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError
from django.test import Client
from django.utils import timezone

from items.models import Item
from measurements.models import Measurement

pytestmark = pytest.mark.django_db


def data(**changes):
    result = {
        "user": 1,
        "parameter": 1,
        "amount": 98,
        "value_date": "2026-10-25",
    }
    result.update(changes)
    return result


def test_get_forms_and_post_empty(client):
    before = Measurement.objects.count()
    for url in (
        "/measurements/create/",
        "/measurements/1/edit/",
        "/items/create/",
        "/items/1/edit/",
    ):
        assert client.get(url).status_code == 200
    response = client.post("/measurements/create/", {})
    assert response.status_code == 200
    assert response.context["form"].errors
    assert Measurement.objects.count() == before


def test_create_and_redirect_prevents_repeated_post(client):
    response = client.post("/measurements/create/", data())
    assert response.status_code == 302
    value = Measurement.objects.get(value_date="2026-10-25")
    assert response.url == value.get_absolute_url()
    client.get(response.url)
    assert Measurement.objects.filter(value_date="2026-10-25").count() == 1


@pytest.mark.parametrize(
    "changes,field",
    [
        ({"amount": -5}, "amount"),
        ({"amount": 9999}, "amount"),
        ({"amount": "NaN"}, "amount"),
        ({"value_date": "bad"}, "value_date"),
        (
            {"value_date": str(timezone.localdate() + timedelta(days=1))},
            "value_date",
        ),
    ],
)
def test_invalid_input_not_saved(client, changes, field):
    before = Measurement.objects.count()
    response = client.post("/measurements/create/", data(**changes))
    assert response.status_code == 200
    assert field in response.context["form"].errors
    assert Measurement.objects.count() == before


def test_edit_does_not_conflict_with_itself(client):
    response = client.post(
        "/measurements/1/edit/", data(amount=99, value_date="2026-09-15")
    )
    assert response.status_code == 302
    assert Measurement.objects.get(pk=1).amount == 99


def test_duplicate_rejected_and_cancelled_releases_date(client):
    values = data(value_date="2026-09-15")
    response = client.post("/measurements/create/", values)
    assert response.status_code == 200
    assert response.context["form"].non_field_errors()
    client.get("/measurements/1/cancel/")
    assert Measurement.objects.get(pk=1).status == "ACTIVE"
    response = client.post("/measurements/1/cancel/", follow=True)
    assert response.status_code == 200
    assert "Отменена" in response.content.decode()
    assert Measurement.objects.get(pk=1).status == "CANCELLED"
    assert client.post("/measurements/create/", values).status_code == 302
    assert (
        Measurement.objects.active()
        .filter(user_id=1, parameter_id=1, value_date="2026-09-15")
        .count()
        == 1
    )


def test_status_cannot_be_injected(client):
    client.post("/measurements/create/", data(status="CANCELLED", id=1))
    obj = Measurement.objects.get(value_date="2026-10-25")
    assert obj.status == "ACTIVE"
    assert obj.pk != 1


def test_csrf_protection():
    from homepage.models import User

    client = Client(enforce_csrf_checks=True)
    client.force_login(User.objects.get(pk=1))
    assert client.post("/measurements/create/", data()).status_code == 403
    assert client.post("/measurements/1/cancel/").status_code == 403
    client.get("/measurements/create/")
    token = client.cookies["csrftoken"].value
    response = client.post(
        "/measurements/create/", data(csrfmiddlewaretoken=token)
    )
    assert response.status_code == 302


def test_integrity_error_shows_form_error(client):
    with patch(
        "measurements.forms.MeasurementForm.save", side_effect=IntegrityError
    ):
        response = client.post("/measurements/create/", data())
    assert response.status_code == 200
    assert response.context["form"].non_field_errors()


def test_filter_form_invalid_and_status_history(client):
    Measurement.objects.filter(pk=1).update(status="CANCELLED")
    response = client.get("/measurements/?status=CANCELLED&sort=amount")
    assert [v.pk for v in response.context["values"]] == [1]
    for query in ("date=bad", "sort=bad", "parameter=no"):
        response = client.get("/measurements/?" + query)
        assert response.context["form"].errors
        assert not list(response.context["values"])


def test_image_upload_display_and_reject_invalid(client, settings, tmp_path):
    settings.MEDIA_ROOT = tmp_path
    stream = io.BytesIO()
    Image.new("RGB", (100, 100), "navy").save(stream, format="PNG")
    image = SimpleUploadedFile("jacket.png", stream.getvalue(), "image/png")
    response = client.post(
        "/items/create/",
        {
            "user": 1,
            "name": "Куртка для проверки",
            "size": "M",
            "image": image,
        },
    )
    assert response.status_code == 302
    item = Item.objects.get(name="Куртка для проверки")
    assert (tmp_path / item.image.name).is_file()
    assert item.image.url in client.get(response.url).content.decode()
    bad_file = SimpleUploadedFile("fake.png", b"not an image", "image/png")
    response = client.post(
        "/items/create/",
        {
            "user": 1,
            "name": "Плохой файл",
            "size": "M",
            "image": bad_file,
        },
    )
    assert "image" in response.context["form"].errors
    assert not Item.objects.filter(name="Плохой файл").exists()


@pytest.mark.parametrize(
    "url",
    [
        "/measurements/99999/edit/",
        "/measurements/99999/cancel/confirm/",
        "/items/99999/edit/",
        "/items/missing/",
        "/measurements/99999/",
    ],
)
def test_missing_objects_show_custom_404(client, settings, url):
    settings.DEBUG = True
    response = client.get(url)
    assert response.status_code == 404
    assert "На главную" in response.content.decode()
