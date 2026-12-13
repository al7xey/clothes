import pytest
from django.urls import reverse
from items.models import Item

pytestmark = pytest.mark.django_db


def test_slug_is_also_owner_scoped(client):
    foreign = Item.objects.get(pk=2)
    assert client.get(foreign.get_absolute_url()).status_code == 404


def test_create_ignores_submitted_owner(client, owner, other_user):
    response = client.post(
        reverse("items:create"),
        {"name": "Шарф", "size": "M", "user": other_user.pk},
    )
    item = Item.objects.get(name="Шарф")
    assert response.url == item.get_absolute_url()
    assert item.user == owner


def test_edit_cannot_transfer_ownership(client, owner, other_user):
    response = client.post(
        reverse("items:edit", args=[1]),
        {"name": "Новая куртка", "size": "L", "user": other_user.pk},
    )
    item = Item.objects.get(pk=1)
    assert response.status_code == 302
    assert item.user == owner and item.name == "Новая куртка"
