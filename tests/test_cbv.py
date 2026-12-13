import pytest
from django.urls import resolve, reverse
from django.views.generic import TemplateView, ListView, DetailView

from homepage.views import HomeView
from measurements.views import MeasurementListView, MeasurementDetailView

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("name,cls,base,args", [
    ("homepage:index", HomeView, TemplateView, []),
    ("measurements:list", MeasurementListView, ListView, []),
    ("measurements:detail", MeasurementDetailView, DetailView, [1]),
])
def test_routes_use_cbv(name, cls, base, args):
    assert resolve(reverse(name, args=args)).func.view_class is cls
    assert issubclass(cls, base)


def test_title_and_empty_list(client):
    response = client.get(reverse("measurements:list"), {"q": "nothing"})
    assert response.status_code == 200
    assert not list(response.context["values"])
    assert response.context["title"] == "Мерки"


@pytest.mark.parametrize("page", ["999", "bad", "0", "-1"])
def test_invalid_page_is_404(client, page):
    assert client.get(reverse("measurements:list"), {
        "page": page}).status_code == 404
