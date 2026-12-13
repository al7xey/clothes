import pytest
from django.urls import resolve, reverse
from measurements import views


@pytest.mark.parametrize(
    "name,args,view",
    [
        ("list", [], views.MeasurementListView),
        ("detail", [1], views.MeasurementDetailView),
        ("create", [], views.MeasurementCreateView),
        ("edit", [1], views.MeasurementUpdateView),
    ],
)
def test_named_cbv_routes(name, args, view):
    match = resolve(reverse("measurements:" + name, args=args))
    assert match.func.view_class is view
